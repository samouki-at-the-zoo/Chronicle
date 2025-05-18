from classification.match import MatchConfig, export_classification_results

texas__match_config = MatchConfig(
    data_file="./out/texas/article_content.json",
    output_dir="./out/texas/classifications",
    newspaper="The Texas Tribune",
)


arizona__match_config = MatchConfig(
    data_file="./out/arizona/article_content.json",
    output_dir="./out/arizona/classifications",
    newspaper="Arizona Daily",
)

sandiego__match_config = MatchConfig(
    data_file="./out/sandiego/article_content.json",
    output_dir="./out/sandiego/classifications",
    newspaper="The San Diego Union-Tribune",
)

if __name__ == "__main__":
    # Export classification results
    print("Starting article classification export")

    print(f"Exporting {texas__match_config.NEWSPAPER} articles")
    export_classification_results(texas__match_config)

    print(f"Exporting {arizona__match_config.NEWSPAPER} articles")
    export_classification_results(arizona__match_config)

    print(f"Exporting {sandiego__match_config.NEWSPAPER} articles")
    export_classification_results(sandiego__match_config)

    print("Finished article classification export")
    print("ok")
