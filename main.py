import pandas as pd
from rapidfuzz import fuzz, process
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
import pandas as pd
from Sastrawi.Dictionary.ArrayDictionary import ArrayDictionary
from Sastrawi.StopWordRemover.StopWordRemover import StopWordRemover
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory


factory = StopWordRemoverFactory()
default_stopwords = factory.get_stop_words()
custom_stopwords = ["nya"]
combined_stopwords = default_stopwords + custom_stopwords
dictionary = ArrayDictionary(combined_stopwords)
stopword_remover = StopWordRemover(dictionary)


def tokenize(text_input:str):
    cleaned_text = stopword_remover.remove(text_input.lower())
    token = cleaned_text.split()
    
    return token

def get_quantity(text):
    stopwords = set(factory.get_stop_words()+custom_stopwords)
    segments = []
    current_chunk = []
    
    for word in text.split():
        # Strip punctuation if needed for the stopword check
        clean_word = word.lower().strip(".,!?;:\"'()")
        
        if clean_word in stopwords:
            if current_chunk:
                segments.append(" ".join(current_chunk))
                current_chunk = []
        else:
            current_chunk.append(word)

    # Append any remaining words at the end
    if current_chunk:
        segments.append(" ".join(current_chunk))

    print(segments,"<<")
    # === PROBLEM: nya, ama, dll belum di normalisasi, gunakan LM untuk normalisasi nya
    
    temp = []
    for seg in segments:
        token_input = tokenize(seg)
    
        for i in range(len(token_input)):
            char = token_input[i]
            
            if char.isdigit():
                left = token_input[:i]
                right = token_input[i+1:]
                if len(left) > 0:
                    temp.append(sorted((" ".join(left),char)))
                if len(right) > 0:
                    temp.append(sorted((" ".join(right),char)))
                    
    print(temp)
    return temp

def pred(text,menu):
    words = tokenize(text)
    
    for i in range(len(words)):
        if i > len(words)-1:
            break
        
        char = words[i]
        
        if char.isdigit():
            words.pop(i)
            
    hasil = []
    for n in range(4,-1,-1):                     
        for i in range(len(words) - n + 1):
            cand = " ".join(words[i:i+n])
            m = process.extractOne(cand, menu, scorer=fuzz.token_sort_ratio, score_cutoff=75)
            if m:
                hasil.append((m[1], n, i, m[0], cand))
                
    hasil.sort(key=lambda x: (-x[0], -x[1])) 
    terpakai, terpilih = set(), []
    for score, n, i, nama,cand in hasil:
        span = set(range(i, i+n))
        if span & terpakai or nama in [f[1] for f in terpilih]:
            continue
        terpakai |= span
        terpilih.append((i, nama, score,cand))
    terpilih.sort()                               

    if len(terpilih) <= 0:
        print("Menu tidak di temukan tolong katakan nama menu secara lengkap")
        return
    
    final = []
    for i in range(len(terpilih)):
        banyak = 1
        final.append({"nama menu":terpilih[i][1],"jumlah":banyak,"cand":terpilih[i][-1]})
        
    
        
    return final

if __name__ == "__main__":
    import json
    import pandas as pd
    from gtts import gTTS
    import pygame
    import io
    
    with open("menu_kfc.json", "r", encoding="utf-8") as file:
        data = json.load(file)
    
    data_menu = data["menu"]
    menu = [i["nama"] for i in data_menu]
    print(menu)

    # text_input = "siang bang, aku mau mocha float 2 dong, terus ama colonel burger 3 yaaa"
    text_input = "siang bang, aku mau mocha float 3 dong, terus ama colonel burger sama ayam"
      
    
    selected_menu = pred(text_input,menu)
    menu_qty = get_quantity(text_input)
    
    for data in selected_menu:
        for qty,cand in menu_qty:
            if cand in data["cand"] or data["cand"] in cand:
                data["jumlah"] = qty

    
    total = 0        
    for i in selected_menu:
        nama = i["nama menu"]
        qty = int(i["jumlah"])
        for j in data_menu:
            if nama == j["nama"]:
                i["harga"] = j["harga"] 
                total+= j["harga"]*qty
    print(pd.DataFrame(selected_menu))
    
    print(f"{total} rupiah")
    
    result_text = ", ".join([f"{i["nama menu"]} nya {i["jumlah"]}" for i in selected_menu]) + f", total: {total} rupiah"
    
    buf = io.BytesIO()
    gTTS(result_text, lang="id").write_to_fp(buf)
    buf.seek(0)

    pygame.mixer.init()
    pygame.mixer.music.load(buf, "mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)