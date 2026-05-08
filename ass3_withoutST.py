# write a program to implmement lexical analysis for parts of speech 

import re
nouns = {"dog", "cat", "city", "car", "tree", "boy", "girl"}
verbs = {"run", "eat", "drive", "jump", "is", "are", "was"}
adjectives = {"big", "small", "fast", "beautiful", "happy"}
adverbs = {"quickly", "slowly", "happily"}
pronouns = {"he", "she", "it", "they", "we", "i", "you"}
prepositions = {"in", "on", "at", "under", "over"}
conjunctions = {"and", "or", "but", "because"}
articles = {"a", "an", "the"}



def classify_word(word):
    word = word.lower() 
    
    if word in nouns:
        return "NOUN"
    
    elif word in verbs:
        return "VERB"
    
    elif word in adjectives:
        return "Adjective"
    
    elif word in adverbs:
        return "Adverb"
    
    elif word in pronouns:
        return "Pronoun"
    
    elif word in prepositions:
        return "Preposition"
    
    elif word in conjunctions:
        return "Conjuction"
    
    elif word in articles:
        return "Articles"
    
    else:
        return "UNKNOWN"
    
    

def lexical_anlyzer(text):
    tokens = re.findall(r'\w+', text)
    
    print("\nWord\t\tPart Of Speech")
    print("-----------------------")
    
    for token in tokens:
        pos = classify_word(token)
        print(f"{token}\t\t{pos}")
        
        
text = input("Enter a sentence: ")
lexical_anlyzer(text)
        