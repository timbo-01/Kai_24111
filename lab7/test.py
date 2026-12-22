import re
from collections import Counter
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

def analyze_hacker_news(csv_path: str = "hacker_news.csv") -> None:
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=["title", "num_points", "num_comments", "created_at"]).copy()
    df["created_at"] = pd.to_datetime(df["created_at"])
    df["hour"] = df["created_at"].dt.hour

    stop_words = {"the", "a", "an", "of", "to", "in", "for", "on", "with", "is", "at", "by", "and", "from", "how", "ask", "show", "hn"}
    top_posts = df[df["num_points"] >= df["num_points"].quantile(0.9)]
    words = []
    for title in top_posts["title"].astype(str):
        tokens = re.findall(r"[a-zA-Z]{3,}", title.lower())
        words.extend(w for w in tokens if w not in stop_words)
    top_words = Counter(words).most_common(15)
    print("Самые популярные слова в заголовках:", top_words)

    hourly_stats = df.groupby("hour")["num_points"].mean().reset_index()
    corr = df["num_comments"].corr(df["num_points"])
    print(f"Связь между количеством комментариев и рейтингом поста: {corr:.4f}")

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    w_df = pd.DataFrame(top_words, columns=["word", "count"])
    sns.barplot(data=w_df, x="count", y="word", ax=axes[0], palette="viridis")
    axes[0].set_title("Популярные слова в заголовках")

    sns.lineplot(data=hourly_stats, x="hour", y="num_points", marker="o", ax=axes[1])
    axes[1].set_title("Начисление очков от времени (UTC)")
    axes[1].set_xticks(range(0, 24, 2))

    sns.scatterplot(data=df, x="num_comments", y="num_points", alpha=0.4, ax=axes[2])
    axes[2].set_title(f"Комментарии vs Рейтинг (r = {corr:.2f})")

    plt.tight_layout()
    plt.savefig("hn_analysis_report.png", dpi=150)
    plt.show()

if __name__ == "__main__":
    analyze_hacker_news("hacker_news.csv")