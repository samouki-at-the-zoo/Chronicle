import os

if __name__ == "__main__":
    curr_output_dir = "./out/texas"
    new_output_dir = "./out/texas/classifications"

    for file in os.listdir(curr_output_dir):
        if file.startswith("classifications_batch"):
            timestamp = file.split("_")[-1]
            os.rename(
                f"{curr_output_dir}/{file}",
                f"{new_output_dir}/batch_{timestamp}.json",
            )
