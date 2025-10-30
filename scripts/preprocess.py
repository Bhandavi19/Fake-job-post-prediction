import pandas as pd
import re

def load_data(file_path):
    """Load dataset from CSV file"""
    df = pd.read_csv(file_path)
    return df

def clean_text(text):
    """Clean text using regex"""
    text = str(text).lower()
    text = re.sub(r'http\S+|www.\S+', '', text)  # Remove URLs
    text = re.sub(r'[^a-zA-Z\s]', '', text)     # Remove punctuation/numbers
    text = re.sub(r'\s+', ' ', text).strip()    # Remove extra whitespace
    return text

def clean_data(df):
    """Perform preprocessing on the dataset"""
    df = df.copy()

    # Drop unnecessary columns
    drop_cols = ['salary_range', 'department', 'logo', 'telecommuting',
                 'has_company_logo', 'has_questions', 'employment_type',
                 'required_experience', 'required_education']
    df.drop(columns=[col for col in drop_cols if col in df.columns], inplace=True)

    # Handle missing values
    df.fillna('', inplace=True)

    # Combine relevant text features
    df['text'] = (df['title'] + ' ' + df['location'] + ' ' + 
                  df['company_profile'] + ' ' + df['description'] + 
                  ' ' + df['requirements'] + ' ' + df['benefits'])
    df['text'] = df['text'].apply(clean_text)

    # Drop the original individual text columns
    df.drop(columns=['title', 'location', 'company_profile', 'description',
                     'requirements', 'benefits'], inplace=True)

    return df

# Main execution
if __name__ == "__main__":
    # Load the original dataset
    file_path = './data/fake_job_postings.csv'  # Corrected the path
    df = load_data(file_path)
    print("Data loaded successfully.")

    # Clean the data
    df_cleaned = clean_data(df)
    print("Data preprocessing complete.")

    # Save the cleaned data
    df_cleaned.to_csv('./data/fake_job_postings_cleaned.csv', index=False)
    print("Cleaned data saved to './data/fake_job_postings_cleaned.csv'")
