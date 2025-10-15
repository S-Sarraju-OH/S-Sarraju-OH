# Code for TJR Injection Consolidation | HAI Use Case
import sys
import pandas as pd
from datetime import datetime, timedelta

# set parameters
input_file = sys.argv[1]
output_file = sys.argv[2]
today = datetime.today()

# Review 60-97 days to analyze potential series. Review 89-97 days for patient contact list
start_date = (today - timedelta(days=97)).replace(hour=0,minute=0,second=0,microsecond=0)
end_date = today - timedelta(days=60)
report_date = (today - timedelta(days=89)).replace(hour=0,minute=0,second=0,microsecond=0)

# read in script, set values, and filter
df = pd.read_csv(input_file)
print(df.head())
print(df.columns)
print(df.dtypes)

# DateTime conversion and date filters to 60-97 day window
df['ENCOUNTER_DATE'] = pd.to_datetime(df['ENCOUNTER_DATE'])
filter_df = df[(df['ENCOUNTER_DATE'] >= start_date) & (df['ENCOUNTER_DATE'] <= end_date)]

# detect bilateral duplicates, remove + republish
filter_df = filter_df.sort_values(by='ENCOUNTER_DATE')
deduped_df = filter_df.drop_duplicates(subset=['MRN','LATERALITY'],keep='first')
duplicate_mrn_mask = deduped_df['MRN'].duplicated(keep=False)
deduped_df.loc[duplicate_mrn_mask, 'LATERALITY'] = 'BILATERAL'
deduped_df.loc[duplicate_mrn_mask, 'CARE_GAP_KOOS_RIGHT'] = 'Y'
deduped_df.loc[duplicate_mrn_mask, 'CARE_GAP_KOOS_LEFT'] = 'Y'
deduped_df = deduped_df.drop_duplicates(subset=['MRN','LATERALITY'])

# provide only the last week's worth of encounters and output to destination
final_df = deduped_df[deduped_df['ENCOUNTER_DATE'] <= report_date]
final_df.to_csv(output_file, index=False, encoding='utf-8-sig', lineterminator='\n')

# Read and print raw bytes
with open(output_file, 'rb') as f:
    all_bytes = f.read()
    print("---- Raw Bytes ----")
    print(all_bytes)

# Read and print decoded content
with open(output_file, 'r', encoding='utf-8-sig') as f:
    content = f.read()
    print("---- Decoded Text ----")
    print(content)

