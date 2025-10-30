from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import pandas as pd

def feature_engineering(df):
    """Converts text data into numerical features using TF-IDF"""
    # Initialize the TF-IDF vectorizer
    vectorizer = TfidfVectorizer(max_features=5000)  # You can tweak max_features based on the model complexity

    # Apply the vectorizer to the 'text' column from the cleaned data
    X = vectorizer.fit_transform(df['text'])  # 'text' column has the combined text data

    # Convert the sparse matrix to a dense array
    X_features = X.toarray()

    # Save the vectorizer for future use (like in your web app)
    joblib.dump(vectorizer, './models/vectorizer.pkl')

    return X_features

# Example usage
if __name__ == "__main__":
    # Load the preprocessed data (corrected the file path)
    df = pd.read_csv('./data/fake_job_postings_cleaned.csv')  # Updated path

    # Get the feature matrix from the feature engineering process
    X_features = feature_engineering(df)

    # Check if features were generated correctly
    print("Feature matrix shape:", X_features.shape)
