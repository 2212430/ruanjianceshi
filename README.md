# 微服务系统部署、测试与维护 — 实验项目

南开大学软件学院「微服务系统部署、测试与维护」课程实验仓库，包含 SockShop 微服务部署、监控采集、自动化测试及三篇论文算法复现的完整材料。

## 目录结构

| 路径 | 说明 |
|------|------|
| `综合实验报告.md` / `综合实验报告.docx` | 整合后的总实验报告 |
| `实验数据提取过程.txt` | JMeter 基准压测与 ChaosMesh 故障注入时序记录 |
| `OneLog实验报告_含图版.docx` | OneLog 日志异常检测实验报告 |
| `Donut实验报告.docx` | Donut KPI 异常检测实验报告 |
| `DejaVu 论文复现完整记录文档.md` | DejaVu 故障根因定位复现记录 |
| `lab4/` | 白盒测试实验（pytest / mock） |
| `microservices-demo/` | SockShop 微服务演示及 OneLog 复现包 |
| `JMeter-BlazeDemo-Test/` | JMeter 性能测试示例 |

## 实验概要

- **阶段一**：Minikube + SockShop 部署，论文阅读（OneLog / Donut / DejaVu）
- **阶段二**：Prometheus & Grafana 监控，ChaosMesh 故障注入
- **阶段三**：JMeter 性能测试，Selenium 功能测试
- **阶段四**：算法复现与结果分析

## 主要结果

| 算法 | 任务 | 关键指标 |
|------|------|----------|
| OneLog | 日志异常检测 | 验证集 F1=0.9091，测试集 F1=1.0000 |
| Donut | KPI 异常检测 | Segment-adjusted F1=0.9863 |
| DejaVu | 故障根因定位 | A@3=100% |

## 环境要求

- Docker Desktop、Minikube、kubectl
- Python 3.9+、PyTorch 2.0+
- JMeter、Selenium（阶段三）
- Helm（Prometheus 监控栈）
