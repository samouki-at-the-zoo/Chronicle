import json

if __name__ == "__main__":
    with open("./out/sandiego/article_content.json", "r") as f:
        data = json.load(f)

    data_out = []
    for i, article in enumerate(data, start=1):
        article["ID"] = i
        data_out.append(article)

    with open("./out/sandiego/article_content.json", "w") as f:
        json.dump(data_out, f, indent=4)
