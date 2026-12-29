
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download

REPO_ID = "DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026"

YEARS = [2022, 2023, 2024, 2025]

OUTPUT_DIR = Path("data/raw/mandi_historical")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    api = HfApi()

    print("\nAGRIRoute AI - DATA DOWNLOADER")
    print("=" * 50)

    print("\nConnecting to Hugging Face...")

    files = api.list_repo_files(
        repo_id=REPO_ID,
        repo_type="dataset"
    )

    parquet_files = [
        file for file in files
        if file.endswith(".parquet")
    ]

    print(f"Total Parquet files found: {len(parquet_files)}")

    selected_files = []

    for year in YEARS:
        expected_name = f"mandi_daily_{year}.parquet"

        matches = [
            file for file in parquet_files
            if Path(file).name == expected_name
        ]

        if matches:
            selected_files.extend(matches)
            print(f"FOUND: {year} - {matches[0]}")
        else:
            print(f"WARNING: {year} file not found.")

    if len(selected_files) != len(YEARS):
        raise RuntimeError("One or more yearly files are missing.")

    print("\nStarting downloads...")

    for file in selected_files:
        print(f"\nDownloading: {file}")

        local_path = hf_hub_download(
            repo_id=REPO_ID,
            repo_type="dataset",
            filename=file,
            local_dir=OUTPUT_DIR
        )

        print(f"SUCCESS: {local_path}")

    print("\nALL DOWNLOADS COMPLETED!")


if __name__ == "__main__":
    main()
