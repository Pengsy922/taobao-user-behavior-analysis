import pandas as pd

RAW = 'C:/Users/pengsiyu/Desktop/project_taobao/UserBehavior.csv'
OUT = 'C:/Users/pengsiyu/Desktop/project_taobao/UserBehavior_sample.csv'

sample_users = set(
    pd.read_csv(RAW, usecols=['user_id'], dtype={'user_id': int})['user_id']
    .drop_duplicates().sample(20000, random_state=42)
)
print('抽样用户数:', len(sample_users))

parts = []
for chunk in pd.read_csv(RAW, chunksize=1_000_000):
    parts.append(chunk[chunk['user_id'].isin(sample_users)])
df = pd.concat(parts, ignore_index=True)
df.to_csv(OUT, index=False)
print('采样完成:', df.shape)