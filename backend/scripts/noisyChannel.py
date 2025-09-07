import json
import numpy as np
from collections import Counter
import re
import itertools

# Load the corpus
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\corpus.json", "r", encoding="utf-8") as f:
    corpus_data = json.load(f)

everyday_sentences = corpus_data["everyday_sentences"]
domain_specific_sentences = corpus_data["domain_specific"]

# Combine the sentences into a single corpus for training the language model
corpus = everyday_sentences + domain_specific_sentences

# Build a frequency distribution of words in the corpus
word_freq = Counter()
for sentence in corpus:
    words = re.findall(r'\w+', sentence.lower())
    word_freq.update(words)

# Function to calculate the probability of a word given a previous word (n-gram model)
def P(word, total_words=sum(word_freq.values())):
    return word_freq[word] / total_words if total_words > 0 else 0

# Function to generate possible corrections for a given word
def known(words):
    """Return the subset of `words` that are actually in the vocabulary."""
    return set(w for w in words if w in word_freq)

def edit_distance1(word):
    """Create a set of all the possible edits that are one edit away from `word`."""
    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes = [L + R[1:] for L, R in splits if R]
    transposes = [L + R[1] + R[0:1] + R[2:] for L, R in splits if len(R) > 1]
    replaces = [L + c + R[1:] for L, R in splits for c in alphabet if R]
    inserts = [L + c + R for L, R in splits for c in alphabet]
    return set(deletes + transposes + replaces + inserts)

def edit_distance2(word):
    """Create a set of all the possible edits that are two edits away from `word`."""
    return set(e2 for e1 in edit_distance1(word) for e2 in edit_distance1(e1))

def correct(word):
    """Find the most likely correction for a word."""
    candidates = (known([word]) or 
                  known(edit_distance1(word)) or 
                  known(edit_distance2(word)) or 
                  [word])
    if not candidates:  # If no candidates found, return the original word
        return word
    return max(candidates, key=P)

# Load the predictions from the file
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\predictions.txt", "r", encoding="utf-8") as f:
    predictions = f.read().strip().split()

# Correct the predictions
corrected_predictions = [correct(pred) for pred in predictions]

# Save the corrected predictions to a new file
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\corrected_predictions.txt", "w", encoding="utf-8") as f:
    f.write(" ".join(corrected_predictions))

print("Corrected predictions saved to 'corrected_predictions.txt'.")