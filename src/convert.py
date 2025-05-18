import json
from datetime import datetime

from date_convert import convert_datetime_to_iso


def parse_documents_1(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()

    documents = content.split("<<Start of Document>>")
    documents = [doc for doc in documents if doc.strip()]

    results = []

    for idx, doc in enumerate(documents):
        try:
            header_part = doc.split("<<Body>>")[0].strip()
            body_part = doc.split("<<Body>>")[1].split("<<Classification>>")[0].strip()

            header_lines = header_part.split("\n")

            datetime = header_lines[0].replace("Date and Time:", "").strip()

            headline = ""
            newspaper = ""

            for i, line in enumerate(header_lines):
                if "Client/Matter:" in line and i + 1 < len(header_lines):
                    headline = header_lines[i + 1].strip()
                    if i + 2 < len(header_lines):
                        newspaper = header_lines[i + 2].strip()
                    break

            results.append(
                {
                    "Datetime": convert_datetime_to_iso(datetime),
                    "Headline": headline,
                    "Newspaper": newspaper,
                    "Content": body_part,
                }
            )

        except Exception as e:
            headline = len(doc.split("\n"))
            print(f"Error processing document: {e} {idx}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Processed {len(results)} documents and saved to {output_file}")


def parse_documents_2(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()

    documents = content.split("<<Start of Document>>")
    documents = [doc for doc in documents if doc.strip()]

    results = []

    for idx, doc in enumerate(documents):
        try:
            header_part = doc.split("<<Body>>")[0].strip()
            body_part = doc.split("<<Body>>")[1].strip()

            header_lines = header_part.split("\n")

            date_string = header_lines[2].strip()
            date_object = datetime.strptime(date_string, "%B %d, %Y %A")

            headline = header_lines[0].strip()
            newspaper = header_lines[1].strip()

            print()
            print(date_object.year)

            results.append(
                {
                    "Datetime": date_object.year,
                    "Headline": headline,
                    "Newspaper": newspaper,
                    "Content": body_part,
                }
            )

        except Exception as e:
            headline = len(doc.split("\n"))
            print(f"Error processing document: {e} {idx}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Processed {len(results)} documents and saved to {output_file}")


if __name__ == "__main__":
    parse_documents_2(
        "./out/santafe/SantaFeNewMexican_selected.txt", "./out/santafe/santafe.json"
    )
