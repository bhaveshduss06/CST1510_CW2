import requests
import pandas as pd
from pathlib import Path


def fetch_data():
    """
    Fetch COVID-19 data from the API.
    Return the data as a Python list.
    """

    # API address
    url = "https://disease.sh/v3/covid-19/countries"

    # Request data from the API
    response = requests.get(url, timeout=15)

    # Check if the request was successful
    response.raise_for_status()

    # Convert the response into Python data
    data = response.json()

    # Return the data
    return data

# Call the function to get the API data
data = fetch_data()

# Check the type of data returned
print("Type:", type(data))

# Check whether the data is a dictionary or a list
if isinstance(data, dict):
    print("Keys:", list(data.keys()))
else:
    print("It is already a list of", len(data), "records")


# Import pandas
import pandas as pd

# The API already returns a list
RECORDS_KEY = None

# Get the records from the data
records = data[RECORDS_KEY] if RECORDS_KEY else data

# Convert the records into a DataFrame
table = pd.json_normalize(records, sep="_")

# Show the number of rows and columns
print(table.shape)

# Show the column names
print(list(table.columns))

# Display the first five rows
print(table.head())


# Step 5: Clean the DataFrame

# No columns need renaming
RENAME = {}

# Choose the columns we want to keep
KEEP = [
    "country",
    "continent",
    "cases",
    "deaths",
    "recovered",
    "active",
    "population"
]

# Important columns that cannot be empty
MUST_HAVE = ["country", "continent", "cases"]

# Rename columns if needed
tidy = table.rename(columns=RENAME)

# Keep only the selected columns
tidy = tidy[KEEP]

# Remove rows with missing important values
tidy = tidy.dropna(subset=MUST_HAVE)

# Show the number of rows and columns
print(tidy.shape)

# Display the first five rows
print(tidy.head())

# Save the cleaned data into the DATA folder
from pathlib import Path

# Create the DATA folder if it does not exist
data_folder = Path("DATA")
data_folder.mkdir(exist_ok=True)

# Save the cleaned data as a CSV file
tidy.to_csv(data_folder / "raw.csv", index=False)

# Confirm that the file was saved
print("Data saved successfully!")