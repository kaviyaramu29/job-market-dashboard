import pandas as pd
import re

# Load the Excel file
df = pd.read_excel("internshala_internships.xlsx")

# Drop fully empty rows
df.dropna(how="all", inplace=True)

# Strip whitespaces from all string fields
df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

# Function to extract min and max stipend
def parse_stipend_safe(stipend):
    if pd.isna(stipend):
        return (None, None)
    stipend = stipend.replace("₹", "").replace("/month", "").strip().lower()
    match = re.findall(r'\d+', stipend)
    if len(match) == 2:
        return (int(match[0]), int(match[1]))
    elif len(match) == 1:
        return (int(match[0]), int(match[0]))
    else:
        return (None, None)

# Function to convert "Posted" like "1 week ago" to days
def convert_posted(posted):
    if isinstance(posted, str):
        posted = posted.lower()
        if "week" in posted:
            return int(re.search(r'\d+', posted).group()) * 7
        elif "day" in posted:
            return int(re.search(r'\d+', posted).group())
        elif "month" in posted:
            return int(re.search(r'\d+', posted).group()) * 30
    return None

# Apply transformations
df[["min_stipend", "max_stipend"]] = df["Stipend"].apply(lambda x: pd.Series(parse_stipend_safe(x)))
df["days_ago_posted"] = df["Posted"].apply(convert_posted)

# Select and reorder useful columns
columns_to_keep = [
    "Title", "Company", "Location", "Duration", "Stipend", 
    "min_stipend", "max_stipend", "days_ago_posted"
]
df_cleaned = df[columns_to_keep]

# Save to new Excel
df_cleaned.to_excel("cleaned_internshala_data.xlsx", index=False)

print("✅ Cleaned data saved as 'cleaned_internshala_data.xlsx'")
