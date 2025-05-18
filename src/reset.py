import os

from utils.utils import next_step


def recursive_delete(path):
    """Recursively delete a directory and its contents."""
    if os.path.isdir(path):
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                recursive_delete(item_path)
            else:
                os.remove(item_path)
        os.rmdir(path)
    elif os.path.isfile(path):
        os.remove(path)
    return


def reset():
    warning = "WARNING: This will delete all processed data, classifications, and progress files."
    print(warning)

    print("All processing will need to start from the beginning.")
    if not next_step("Are you sure you want to reset all data?"):
        print("Reset cancelled.")
        return False

    print("Proceeding with reset...")

    for dir in os.listdir("./out"):
        dir_path = os.path.join("./out", dir)
        if os.path.isdir(dir_path):
            # delete the file called `processed_articles.txt`
            processed_articles_path = os.path.join(dir_path, "processed_articles.txt")
            if os.path.exists(processed_articles_path):
                os.remove(processed_articles_path)

            # delete the file called `failed_articles.txt`
            failed_articles_path = os.path.join(dir_path, "failed_articles.txt")
            if os.path.exists(failed_articles_path):
                os.remove(failed_articles_path)

            # delete the directory called `classifications`
            classifications_path = os.path.join(dir_path, "classifications")
            if os.path.exists(classifications_path):
                recursive_delete(classifications_path)

            # create new directory called `classifications`
            os.mkdir(classifications_path)

            # create new file called `processed_articles.txt`
            with open(processed_articles_path, "w") as f:
                f.write("")
            # create new file called `failed_articles.txt`
            with open(failed_articles_path, "w") as f:
                f.write("")

    print("Reset complete.")


if __name__ == "__main__":
    reset()
    print("ok")
