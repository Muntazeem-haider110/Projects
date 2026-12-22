import customtkinter as ctk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import threading

# ============================================
# Backend Functions
# ============================================

# 1. punctuationremover function takes a string parameter text turn it into lowercase and removes all punctuations from it

def punctuationremover(text):
    text = text.lower()
    punctuation = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~0123456789"
    
    for char in text:
        for p in punctuation:
            if char == p:
                text = text.replace(char, "")
    return text

# 2. get_quotes opens the file in read mode, quotes_raw stores each line removing leading and trailing spaces and ignoring empty lines in a list,quotes clean applies punctuationremover to each quote in quotes_raw and stores it as a list. The function returns both lists

def get_quotes(filename):
    with open(filename, "r", encoding="utf-8") as file:
        quotes_raw = []
        for line in file:
            if line.strip():
                quotes_raw.append(line)
        
        quotes_clean = []
        for q in quotes_raw:
            clean = punctuationremover(q)
            quotes_clean.append(clean)

    return quotes_raw, quotes_clean

# 3. tfidf takes list of quotes as parameter. vectorizer is a tfidf object. tfidf_matrix applies fit and transform to the vectorizer object with quotes. It basically does 2 things, fit learns the vocablary (each word of every quote) and gives it an index. transform converts each quote into a numeric vector. TF-IDF is a 2d list where each row is a quote and each colonm represents a word (the words of all quotes)

def tfidf(quotes):
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(quotes) #[[100,000 elements],[100000],[],[]....]   
    return vectorizer, tfidf_matrix

# 4. embedings takes a parameter quotes which is a list. model is a pre trained model called 'all-MiniLM-L6-v2'. This model converts scentences into vectors representing thier meaning. embedd is a 2D list where each row is a vector representing the quote's meaning

def embedings(quotes):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embedd = model.encode(quotes) #[[],[],[]]
    return model, embedd

#5. load_history function opens history.txt in read mode and reads each line splitting it at : to get the word and its count storing them in a dictionary. If the file does not exist it returns an empty dictionary

def load_history():#so this will read the past history
    history = {}
    try:
        with open("history.txt", "r") as file:
            for line in file:
                line = line.strip()
                if ":" in line:
                    word, count = line.split(":", 1)
                    history[word.strip()] = int(count.strip())
    except FileNotFoundError:
        return {}
    return history

#6. save_history puts the dictionary back in a text ile so it doesnt get lost when the program ends

def save_history(history):#this will save history after the user conversation
    with open("history.txt", "w") as file:
        for word, count in history.items():
            file.write(word + ':' + str(count) + '\n')

#7. update_history takes the history dictionary and user_clean string as parameters. It splits user_clean into words and adds 1 to count of all words from user_clean in dictionary

def update_history(history, user_clean):
    for word in user_clean.split():
        history[word] = history.get(word, 0) + 1

#8. highest_history loops over the dictionary to find all words that have the highest coun and outputs a string with words seperated by a string

def highest_history(history):
    if not history:
        return None
    strr = ""
    maximum = max(history.values())
    for word, count in history.items():
        if count == maximum:
            strr += word + " "
    return strr.strip()


# 9. avg_similarity takes parameters  user_input (string) clean_quotes and raw_quotes (list) vectorizer (tfidf object) model ('all-MiniLM-L6-v2') embedd (2D list where each row is a vector representing the quote's meaning) 
#user clean removes all spaces and punctuations from user input
#tfidf_user_vec uses the vectorizer object on user input and transform converts it into a vector
#tfidf_scores is a list with a number of 0 to 1 on each index telling how similar each quote is to the tfidf_user_vec... the index matches the quote index in raw_quotes and clean_quotes
#user_embed_vec is a list with the vector of user_input. [0] is used becouse model.encode outputs 2d list
# embed_scores is a list with a number of 0 to 1 on each index telling how similar each quote is to the user_embed_vec... the index matches the quote index in raw_quotes and clean_quotes
#final_scores is a list that just averages both the embed_scores and tfidf_scores
# max_index finds the index with max similarity == the index of raw_quotes to use to get the quote with max similarity


def avg_similarity(user_input, clean_quotes, raw_quotes, vectorizer, tfidf_matrix, model, embedd, alpha):
    user_clean = punctuationremover(user_input)
    tfidf_user_vec = vectorizer.transform([user_clean])
    tfidf_scores = cosine_similarity(tfidf_user_vec, tfidf_matrix).flatten() #array 4000 
    
    user_embed_vec = model.encode([user_input])[0]
    embed_scores = cosine_similarity([user_embed_vec], embedd).flatten() #array 4000
    
    final_scores = alpha * tfidf_scores + (1 - alpha) * embed_scores #array 4000
    
    max_index = 0
    max_value = final_scores[0]
    for i in range(1, len(final_scores)):
        if final_scores[i] > max_value:
            max_value = final_scores[i]
            max_index = i
    
    return raw_quotes[max_index], final_scores[max_index]


# ============================================
# GUI
# ============================================

#Set tkinter window to dark mode and default theme to blue
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

#creates the main window of ctkinter as root. 900*700 is its default resolution
root = ctk.CTk()
root.title("Motivational Quote Finder")
root.geometry("900x700")

#grid is configured so the row 1 and col 0 takes 100% priority in expandingg if window is resized
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)

#A frame is created for the title with row= 0 and col = 0, sticky ew allows horizontal streching
header_frame = ctk.CTkFrame(root, fg_color="#1a1a1a")
header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)

title_label = ctk.CTkLabel(
    header_frame,
    text="✨ Motivational Quote Finder",
    font=("Helvetica", 24, "bold"),
    text_color="#ffffff"
)
title_label.pack(pady=15, padx=20)

#Another frame with row = 1 and col = 0 for the main chat area, sticky nsew allows stretching both horizontal and vertical
chat_frame = ctk.CTkFrame(root, fg_color="#0f0f0f")
chat_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=15)
chat_frame.grid_rowconfigure(0, weight=1)
chat_frame.grid_columnconfigure(0, weight=1)

# Chat display that expands till word boundaries hence allows scrollable
chat_display = ctk.CTkTextbox(
    chat_frame,
    wrap="word",
    font=("Helvetica", 18),
    fg_color="#1a1a1a",
    text_color="#ffffff",
    border_width=0
)
chat_display.grid(row=0, column=0, sticky="nsew")
chat_display.configure(state="disabled") #disabled so person cant type anything in it

#Input frame with row=2 bellow everything, that can expand horizontally (sticky = ew) 
input_frame = ctk.CTkFrame(root, fg_color="#1a1a1a")
input_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=15)
input_frame.grid_columnconfigure(0, weight=1)

user_input = ctk.CTkEntry(
    input_frame,
    placeholder_text="What kind of inspiration do you need?",
    font=("Helvetica", 18),
    fg_color="#2d2d2d",
    text_color="#ffffff",
    border_width=1,
    border_color="#404040",
    height=50
)
user_input.grid(row=0, column=0, sticky="ew", padx=(0, 10))

#Display user text on chat space and initiate process to get quote
def send_message():
    user_text = user_input.get() #retrieves the text typed into the entry box.
    if not user_text.strip():#prevents sending empty messages (ignores whitespace-only input).
        return
    
    # Validate cleaned input length
    user_clean = punctuationremover(user_text)
    if len(user_clean) < 3:
        chat_display.configure(state="normal")#- (state="normal") so you can insert text.
        chat_display.insert("end", "⚠️ Error:\n", "error")
        chat_display.insert("end", "Input must be at least 3 characters after removing punctuation\n\n", "error")
        chat_display.configure(state="disabled")
        chat_display.see("end")#- Scrolls to the end (see("end")) so the error is visible.
        user_input.delete(0, "end") 
        return
    
    # Display user text
    chat_display.configure(state="normal")
    chat_display.insert("end", "You:\n", "user_label")
    chat_display.insert("end", user_text + "\n\n", "user_msg")
    chat_display.configure(state="disabled")
    chat_display.see("end")
    
    user_input.delete(0, "end")
    
    # Process in background
    threading.Thread(target=get_quote_response, args=(user_text,True), daemon=True).start()

#Process to get quote
def get_quote_response(user_text,flag):
    try:
        user_clean = punctuationremover(user_text)
        
        if flag:    # Update history
            history = load_history()# open history file and load previous history
            update_history(history, user_clean)#upload history with new input
            save_history(history)
        
        # Get quote
        best_quote, score = avg_similarity(
            user_text, clean_quotes, raw_quotes,
            vectorizer, tfidf_matrix, model, embedd, alpha=0.25
        )
        
        # Display response
        chat_display.configure(state="normal")
        chat_display.insert("end", "Quote Finder:\n", "bot_label")# quote Finder show 
        chat_display.insert("end", best_quote.strip() + "\n", "bot_msg")# put best quote,bot msg = stylr format
        chat_display.insert("end", f"Similarity Score: {score:.4f}\n\n", "score")
        chat_display.configure(state="disabled")
        chat_display.see("end")
    except Exception as e: # Display error
        chat_display.configure(state="normal")
        chat_display.insert("end", f"Error: {str(e)}\n\n", "error")
        chat_display.configure(state="disabled")


send_button = ctk.CTkButton(
    input_frame,
    text="➤",
    font=("Helvetica", 16),
    width=50,
    height=50,
    fg_color="#0d7fc3",
    hover_color="#0a5fa8",
    command=send_message
)
send_button.grid(row=0, column=1)


# Color Tags
chat_display.tag_config("user_label", foreground="#10a37f")
chat_display.tag_config("user_msg", foreground="#ffffff")
chat_display.tag_config("bot_label", foreground="#10a37f")
chat_display.tag_config("bot_msg", foreground="#ececec")
chat_display.tag_config("score", foreground="#888888")
chat_display.tag_config("error", foreground="#ff6b6b")

# Load Backend Data
def load_backend():
    global raw_quotes, clean_quotes, vectorizer, tfidf_matrix, model, embedd
    try:
        chat_display.configure(state="normal")
        chat_display.insert("end", "Loading model", "bot_label")
        chat_display.configure(state="disabled")
        
        raw_quotes, clean_quotes = get_quotes("quotes2.txt")
        vectorizer, tfidf_matrix = tfidf(clean_quotes)
        model, embedd = embedings(clean_quotes)
        
        chat_display.configure(state="normal")
        chat_display.delete("1.0", "end") #Clears all old messages
        chat_display.insert("end", "✨ Quote Finder Ready!\n\n", "bot_label")
        chat_display.insert("end", "Ask for inspiration and get a motivational quote tailored to your mood.\n\n", "bot_msg")
        
        # Show top word if exists
        history = load_history()
        top_word = highest_history(history)
        if top_word:
            chat_display.insert("end", f"Your most searched topic: {top_word}\n\n", "score")
            chat_display.insert("end", f"Here is a quote on: {top_word}\n\n", "score")
            
            # Get quote based on top_word
            try:
                best_quote, score = avg_similarity(
                    top_word, clean_quotes, raw_quotes,
                    vectorizer, tfidf_matrix, model, embedd, alpha=0.25
                )
                chat_display.insert("end", best_quote.strip() + "\n\n", "bot_msg")
            except Exception as quote_error:
                chat_display.insert("end", f"Could not fetch quote: {str(quote_error)}\n\n", "error")
        
        chat_display.configure(state="disabled")
    except Exception as e:
        chat_display.configure(state="normal")
        chat_display.insert("end", f"Error loading model: {str(e)}\n", "error")
        chat_display.configure(state="disabled")


# Enter key to send message the same thing the button does
def on_enter(event):
    send_message()

user_input.bind("<Return>", on_enter)

# Start loading backend in background
threading.Thread(target=load_backend, daemon=True).start()


# Run GUI
root.mainloop()
