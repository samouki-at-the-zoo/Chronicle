import json

if __name__ == "__main__":
    article_content_file = "./out/texas/article_content.json"

    with open(article_content_file, "r") as f:
        content = json.load(f)

    data_out = []
    for article in content:
        article["Datetime"] = article["Datetime"][:10]
        data_out.append(article)

    with open(article_content_file, "w") as f:
        json.dump(data_out, f, indent=4)
