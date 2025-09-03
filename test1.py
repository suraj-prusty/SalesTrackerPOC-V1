import pandas as pd
leads_df = pd.read_csv('updated_leads_extended.csv')
def calls(df):
    total_calls = 45
    pending = len(df)
    done = total_calls - pending 
    return total_calls, pending, done
total_calls, pending, done = calls(leads_df)
print(total_calls, pending, done)