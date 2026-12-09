# 数据说明

本目录只存放数据说明文档。**所有数据文件（csv/pkl/db）均不入库**，由脚本现场生成，GitHub 仓库中本目录仅含本 README。

## 原始数据

- 来源：阿里巴巴天池《淘宝用户购物行为数据集》
- 地址：https://tianchi.aliyun.com/dataset/649
- 文件：UserBehavior.csv.zip（约 905MB，解压后约 3.7GB）
- 时间范围：2017-11-25 ~ 2017-12-03（约 9 天，约 100 万用户，约 1 亿条记录）

## 字段说明

| 字段 | 含义 |
|---|---|
| user_id | 用户 ID |
| item_id | 商品 ID |
| category_id | 商品类目 ID |
| behavior_type | 行为类型：pv 点击 / fav 收藏 / cart 加购 / buy 购买 |
| timestamp | 行为时间戳（秒级，UTC） |

注意：原始 CSV **无表头行**，读取时需显式指定列名。

## 数据生成流水线（按顺序执行即可复现）

```
UserBehavior.csv (天池下载, 不入库)
    │  sample_data.py  ← 按用户整群采样 2 万人
    ▼
UserBehavior_sample.csv (约 200 万行, 不入库)
    │  notebooks/01_data_cleaning.ipynb  ← 清洗 + 窗口过滤 + Session 切分
    ▼
cleaned.pkl (清洗中间产物, 不入库)
    │  notebooks/02 内含 SQL 执行器  ← 载入 SQLite
    ▼
taobao.db (SQL 中间产物, 不入库)
```

## 采样策略（重要）

完整数据本机无法直接处理，采样原则：**按用户整群抽样，保留其全部行为记录**，而非按行采样——按行采样会破坏漏斗/留存分析中"同一用户行为序列完整"的前提。

采样质量校验见 `sql/10_sampling_bias.sql`：本地采样人均行为数 99.7 ≈ 官方口径 100，行为类型分布与官方一致，采样无显著偏差。

## 目录内文件的 git 排除规则（.gitignore）

```
data/*.csv    # 原始数据与采样数据（版权 + 体积原因）
data/*.pkl    # 清洗中间产物（可由 notebook 01 复现）
data/*.db     # SQL 中间产物（可由 notebook 02 复现）
```
