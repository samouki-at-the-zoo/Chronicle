import json


import json


def read_json_array_by_chunks(file: str, chunk_size=100):
    with open(file, "r") as f:

        data = json.load(f)

        for i in range(0, len(data), chunk_size):
            yield data[i : i + chunk_size]


if __name__ == "__main__":

    for i, chunk in enumerate(
        read_json_array_by_chunks("./out/texas/article_content.json")
    ):
        print(f"Processing chunk {i+1} with {len(chunk)} entries")
