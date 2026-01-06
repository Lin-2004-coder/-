import pandas as pd
import MeCab
from collections import Counter
import networkx as nx
import matplotlib.pyplot as plt

# --- 1. データの読み込み ---
df = pd.read_csv('fukuyama_data.csv', encoding='utf-8-sig')
texts = df['口コミ本文'].dropna().tolist()

# --- 2. 単語のペア（名詞＋形容詞）を抜き出す ---
tagger = MeCab.Tagger()
all_pairs = []

for text in texts:
    node = tagger.parseToNode(text)
    words = []
    while node:
        f = node.feature.split(',')
        if f[0] in ['名詞', '形容詞']:
            # 【カタカナ対策】node.surface を使うことで「漢字・ひらがな」を保持します(AIに質問)
            word = node.surface
            words.append({'pos': f[0], 'word': word})
        node = node.next
    
    for i in range(len(words) - 1):
        w1, w2 = words[i], words[i+1]
        if {w1['pos'], w2['pos']} == {'名詞', '形容詞'}:
            n = w1['word'] if w1['pos'] == '名詞' else w2['word']
            a = w2['word'] if w1['pos'] == '名詞' else w1['word']
            # 不要な言葉（1文字や形式名詞）を除外
            if len(n) > 1 and n not in ["こと", "もの", "よう", "ところ", "ため"]:
                all_pairs.append((n, a))

# --- 3. 集計とグラフ設定 ---
counts = Counter(all_pairs)
G = nx.Graph()

min_count = 4 
for (n, a), count in counts.items():
    if count >= min_count: 
        G.add_edge(n, a, weight=count)

# 【文字化け対策の核心】Windowsの標準フォント「游ゴシック」をセット（AIに質問「文字化け対策」）
plt.rcParams['font.family'] = 'Yu Gothic'

plt.figure(figsize=(20, 15))
pos = nx.spring_layout(G, k=1.5, seed=42)

# ノードを描く
nx.draw_networkx_nodes(G, pos, node_size=2500, node_color='lightgreen', alpha=0.7)

# 【文字化け対策】フォントをここで直接指定（AIに質問「文字化け対策」）
nx.draw_networkx_labels(G, pos, font_size=14, font_family='Yu Gothic', font_weight='bold')

# 線を描く
edge_weights = [G[u][v]['weight'] * 1.5 for u, v in G.edges()]
nx.draw_networkx_edges(G, pos, width=edge_weights, edge_color='gray', alpha=0.3)

plt.title(f"福山共起ネットワーク（出現回数{min_count}回以上）", fontsize=20)
plt.axis('off')

plt.savefig("result_graph.png", dpi=300) 
print("共起ネットワークの結果を 'result_graph.png' として保存しました。")
plt.show()