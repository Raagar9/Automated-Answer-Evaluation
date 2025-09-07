import json
import numpy as np
from collections import Counter
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim.models import Word2Vec
from nltk.tokenize import sent_tokenize, word_tokenize
import warnings

warnings.filterwarnings(action='ignore')

# Load the corpus
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\corpus.json", "r", encoding="utf-8") as f:
    corpus_data = json.load(f)

everyday_sentences = corpus_data["everyday_sentences"]
domain_specific_sentences = corpus_data["domain_specific"]

# Combine the sentences into a single corpus for training the language model
corpus = everyday_sentences + domain_specific_sentences

# Preprocess the corpus for Word2Vec
data = []
for sentence in corpus:
    temp = [word.lower() for word in word_tokenize(sentence)]
    data.append(temp)

# Create CBOW model
model_cbow = Word2Vec(data, min_count=1, vector_size=100, window=5)
# Create Skip Gram model
model_skipgram = Word2Vec(data, min_count=1, vector_size=100, window=5, sg=1)

def calculate_tfidf_similarity(answer, reference):
    """Calculate cosine similarity using TF-IDF."""
    tfidf_vectorizer = TfidfVectorizer()
    tfidf_matrix = tfidf_vectorizer.fit_transform([answer, reference])
    return (tfidf_matrix * tfidf_matrix.T).A[0, 1]

def calculate_word2vec_similarity(model, word1, word2):
    """Calculate cosine similarity using Word2Vec."""
    return model.wv.similarity(word1, word2)

# Load the predictions from the file
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\corrected_predictions.txt", "r", encoding="utf-8") as f:
    predictions = f.read().strip().splitlines()  # Read line by line

# Load the reference answer from the file
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\uploads\\reference_answer.txt", "r", encoding="utf-8") as f:
    reference_answer = f.read().strip()  # Read the reference answer

# Open a file to store the scores
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\evaluation_scores.txt", "w", encoding="utf-8") as score_file:
    # Evaluate each prediction
    for prediction in predictions:
        # Calculate similarities
        tfidf_score = calculate_tfidf_similarity(prediction, reference_answer)
        
        # Calculate Word2Vec similarities
        words_in_prediction = word_tokenize(prediction.lower())
        words_in_reference = word_tokenize(reference_answer.lower())
        
        word2vec_score_cbow = np.mean([calculate_word2vec_similarity(model_cbow, w1, w2) 
                                        for w1 in words_in_prediction 
                                        for w2 in words_in_reference if w1 in model_cbow.wv and w2 in model_cbow.wv] or [0])
        
        word2vec_score_skipgram = np.mean([calculate_word2vec_similarity(model_skipgram, w1, w2) 
                                            for w1 in words_in_prediction 
                                            for w2 in words_in_reference if w1 in model_skipgram.wv and w2 in model_skipgram.wv] or [0])

        # Prepare output for console and file
        output = (f"Prediction: {prediction}\n"
                  f"TF-IDF Similarity Score: {tfidf_score:.4f}\n"
                  f"Word2Vec CBOW Similarity Score: {word2vec_score_cbow:.4f}\n"
                  f"Word2Vec Skip-Gram Similarity Score: {word2vec_score_skipgram:.4f}\n"
                  f"{'-' * 50}\n")

        # Print to console
        print(output)

        # Write to the score file
        score_file.write(output)

print("Evaluation scores have been saved to 'evaluation_scores.txt'.")
