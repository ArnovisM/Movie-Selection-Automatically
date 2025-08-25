#This process will automatically selct a movie for me and send me the selection

import requests
import json
import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv(".env")

API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.themoviedb.org/3/discover/movie"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


sender_email = os.getenv("sender_email")
password = os.getenv("password")
receiver_email = "receiver@email.com"

if os.path.exists("seen_movies.json"):
    with open("seen_movies.json", "r", encoding="utf-8") as f:
        seen_movies = json.load(f)
else:
    seen_movies = []

movies_genres = ["18", "57", "23", "9648"]

params = {
        "api_key": API_KEY,
        "with_genres": movies_genres,
        "language": "es-ES"
    }

response = requests.get(BASE_URL, params=params)

data = response.json()

movies = data["results"]

movies_sorted = sorted(movies, key=lambda m: m["vote_average"], reverse=True)

movie_best_rated_title = None


for movie in movies_sorted:
    movie_title = movie["original_title"]
    if movie_title in seen_movies:
        continue
    movie_best_rated_title = movie_title
    movie_description = movie["overview"]
    break

if movie_best_rated_title:
    body = f"""La película que verás hoy será: {movie_best_rated_title}.\n
Descripcion: {movie_description}.\n
Disfrútala carnal."""
    msg = MIMEText(body, "plain", "utf-8")
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = "Película recomendada"

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(user=sender_email, password=password)
            server.sendmail(sender_email,receiver_email,msg=msg.as_string())
        print("Correo enviado exitosamente")
    except Exception as e:
        print(f"Error al enviar el correo: {e}")


    seen_movies.append(movie_best_rated_title)
    with open("seen_movies.json", "w", encoding="utf-8") as f:
        json.dump(seen_movies, f, ensure_ascii= False, indent=4)
else:

    print("No hay peliculas nuevas para ver")
