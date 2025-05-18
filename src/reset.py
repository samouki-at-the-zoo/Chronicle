import os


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
    for dir in os.listdir("./out"):
        # for each directory
        # delete the file called `processed_articles.txt`
        # delete the file called `failed_articles.txt`
        # delete the directory called `classifications`

        # create new directory called `classifications`
        # create new file called `processed_articles.txt`
        # create new file called `failed_articles.txt`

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
