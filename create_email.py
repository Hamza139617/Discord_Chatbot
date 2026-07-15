import yagmail
from dotenv import load_dotenv
import os

load_dotenv()
token = os.getenv("YAGMAIL_TOKEN")

def write_email(name : str, topic : str , text : str) ->None:

    """
    Helper function for writting the email
    """


    bot = yagmail.SMTP("hamza139617@gmail.com", token)

    bot.send(
        to=name,
        subject=topic,
        contents=text
    )

    bot.close()