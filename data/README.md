# 数据说明

原始数据：阿里巴巴天池《淘宝用户购物行为数据集》
下载地址：https://tianchi.aliyun.com/dataset/649
文件：UserBehavior.csv.zip（约 905MB，解压后约 3.7GB）

## 字段说明

|字段|含义|
|-|-|
|user\_id|用户 ID|
|item\_id|商品 ID|
|category\_id|商品类目 ID|
|behavior\_type|行为类型：pv 点击 / fav 收藏 / cart 加购 / buy 购买|
|timestamp|行为时间戳（秒级，UTC）|

时间范围：2017-11-25 \~ 2017-12-03（约 9 天，约 100 万用户，约 1 亿条记录）

## 采样策略（重要，README 与报告中需说明）

完整数据本机无法直接处理，采用以下采样方式，保证用户行为序列完整：

```python
# 建议：先随机抽取 5 万用户，保留其全部行为记录（约 500 万行），
# 再以 parquet 格式存储供 notebooks 使用。
# 为什么按用户采样而不是按行采样：按行采样会破坏漏斗/留存分析中
# "同一用户行为序列" 的前提，导致转化路径计算失真。
```

## 注意

* 原始 csv 文件过大，不提交到 Git（.gitignore 已排除）
* 仓库中 UserBehavior\_sample.csv 为代码调试用模拟数据，结构与真实数据一致，无任何业务含义，切勿用于结论

