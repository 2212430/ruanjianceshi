"""Train OneLog on Sock Shop log data (window labels + raw logs)."""

from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

import pytorch_lightning as pl
import torch
from pytorch_lightning.callbacks import ModelCheckpoint
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Dataset

from encoder import CharacterEncoder
from models import HierarchicalCnnModel
from utils import pad2d

PKG_DIR = Path(__file__).resolve().parent
ROOT = PKG_DIR.parent


def _resolve_data_file(name: str) -> Path:
    for base in (PKG_DIR, ROOT):
        candidate = base / name
        if candidate.exists():
            return candidate
    return PKG_DIR / name


LOG_FILE = _resolve_data_file("OneLog_原始日志.txt")
LABEL_FILE = _resolve_data_file("OneLog_窗口标签.csv")
MAX_EVENTS = 64

LOG_PATTERN = re.compile(
    r"^(?P<ts>\S+)\s+\S+\s+\S+\s+\S+\s+-\s+(?P<msg>.+)$"
)
MASK_PATTERN = re.compile(r"\b\d+\b")


def parse_ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ")


def parse_window_ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")


def mask_message(message: str) -> str:
    return MASK_PATTERN.sub("*", message)


def load_window_labels() -> list[tuple[datetime, int]]:
    windows: list[tuple[datetime, int]] = []
    with LABEL_FILE.open(encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            start = parse_window_ts(row["window_start_time"])
            label = int(row["is_anomaly"])
            windows.append((start, label))
    return windows


def load_sequences() -> tuple[list[list[str]], list[int]]:
    windows = load_window_labels()
    window_map = {start: {"label": label, "messages": []} for start, label in windows}

    with LOG_FILE.open(encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            match = LOG_PATTERN.match(line)
            if not match:
                continue
            ts = parse_ts(match.group("ts"))
            window_start = ts.replace(second=0, microsecond=0)
            bucket = window_map.get(window_start)
            if bucket is None:
                continue
            bucket["messages"].append(mask_message(match.group("msg")))

    sequences: list[list[str]] = []
    labels: list[int] = []
    for start, label in windows:
        messages = window_map[start]["messages"]
        if not messages:
            continue
        if len(messages) > MAX_EVENTS:
            messages = messages[:MAX_EVENTS]
        sequences.append(messages)
        labels.append(label)

    return sequences, labels


class WindowLogDataset(Dataset):
    def __init__(self, sequences: list[list[str]], labels: list[int], encoder: CharacterEncoder):
        self.sequences = sequences
        self.labels = labels
        self.encoder = encoder

    def __len__(self) -> int:
        return len(self.sequences)

    def __getitem__(self, index: int):
        x = self.encoder.encode(self.sequences[index])
        y = torch.tensor(self.labels[index], dtype=torch.float32)
        return x, y


def collate(batch):
    x, y = zip(*batch)
    x = pad2d(x, HierarchicalCnnModel.min_input_shape)
    y = torch.tensor(y, dtype=torch.float32)
    return x, [len(item) for item in x], y


def evaluate_loader(model: HierarchicalCnnModel, loader: DataLoader, split_name: str) -> float:
    model.eval()
    all_preds: list[int] = []
    all_targets: list[int] = []
    with torch.no_grad():
        for x, _, y in loader:
            logits = model(x)
            preds = (torch.sigmoid(logits) >= 0.5).int().view(-1)
            all_preds.extend(preds.numpy().tolist())
            all_targets.extend(y.int().view(-1).numpy().tolist())

    score = f1_score(all_targets, all_preds, zero_division=0)
    print(f"\n{split_name} F1: {score:.4f}")
    print(
        classification_report(
            all_targets,
            all_preds,
            target_names=["normal", "anomaly"],
            digits=4,
            zero_division=0,
        )
    )
    return score


def main(max_epochs: int = 10, batch_size: int = 8, positive_class_weight: float = 2.5):
    pl.seed_everything(42, workers=True)

    if not LOG_FILE.exists() or not LABEL_FILE.exists():
        raise FileNotFoundError(
            f"Missing data files. Expected:\n  {LOG_FILE}\n  {LABEL_FILE}"
        )

    checkpoint_dir = PKG_DIR / "checkpoints"
    checkpoint_dir.mkdir(exist_ok=True)

    sequences, labels = load_sequences()
    print(f"Loaded {len(sequences)} window sequences "
          f"(normal={labels.count(0)}, anomaly={labels.count(1)})")

    train_x, test_x, train_y, test_y = train_test_split(
        sequences,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )
    train_x, val_x, train_y, val_y = train_test_split(
        train_x,
        train_y,
        test_size=0.2,
        random_state=42,
        stratify=train_y,
    )

    encoder = CharacterEncoder()
    train_ds = WindowLogDataset(train_x, train_y, encoder)
    val_ds = WindowLogDataset(val_x, val_y, encoder)
    test_ds = WindowLogDataset(test_x, test_y, encoder)

    train_loader = DataLoader(
        train_ds, batch_size=batch_size, shuffle=True, collate_fn=collate, num_workers=0
    )
    val_loader = DataLoader(
        val_ds, batch_size=batch_size, shuffle=False, collate_fn=collate, num_workers=0
    )
    test_loader = DataLoader(
        test_ds, batch_size=batch_size, shuffle=False, collate_fn=collate, num_workers=0
    )

    model = HierarchicalCnnModel(
        max_embedding_indices=encoder.dictionary_length,
        dims=32,
        lr=0.001,
        loss_type="logloss",
        testset_count=1,
        positive_class_weight=positive_class_weight,
    )
    print(f"Using positive_class_weight={positive_class_weight}")

    class LitWrapper(pl.LightningModule):
        def __init__(self, core: HierarchicalCnnModel):
            super().__init__()
            self.core = core

        def training_step(self, batch, batch_idx):
            x, _, y = batch
            y_hat = self.core(x)
            loss = self.core.criterion(y_hat, y)
            self.core.train_f1(y_hat, y.int())
            self.log("train_f1", self.core.train_f1, prog_bar=True, on_epoch=True, on_step=False)
            return loss

        def validation_step(self, batch, batch_idx):
            x, _, y = batch
            y_hat = self.core(x)
            loss = self.core.criterion(y_hat, y)
            self.core.val_f1(y_hat, y.int())
            self.log("val_f1", self.core.val_f1, prog_bar=True, on_epoch=True, on_step=False)
            return loss

        def configure_optimizers(self):
            return torch.optim.RMSprop(self.core.parameters(), lr=self.core.lr)

    wrapper = LitWrapper(model)

    checkpoint_callback = ModelCheckpoint(
        dirpath=str(checkpoint_dir),
        filename="best-{epoch:02d}-{val_f1:.4f}",
        monitor="val_f1",
        mode="max",
        save_top_k=1,
    )

    trainer = pl.Trainer(
        max_epochs=max_epochs,
        accelerator="cpu",
        devices=1,
        callbacks=[checkpoint_callback],
        enable_checkpointing=True,
        logger=False,
        enable_progress_bar=True,
    )
    print(f"Training for {max_epochs} epochs on CPU...")
    trainer.fit(wrapper, train_loader, val_loader)

    best_path = checkpoint_callback.best_model_path
    if best_path:
        print(f"\nBest checkpoint: {best_path}")
        print(f"Best val_f1 during training: {checkpoint_callback.best_model_score:.4f}")
        wrapper = LitWrapper.load_from_checkpoint(best_path, core=model)
        model = wrapper.core
    else:
        print("\nNo checkpoint saved; evaluating last epoch weights.")

    evaluate_loader(model, val_loader, "Validation (best checkpoint)")
    evaluate_loader(model, test_loader, "Test (best checkpoint)")


if __name__ == "__main__":
    main()
