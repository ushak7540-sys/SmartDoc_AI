import pyttsx3


class VoiceAssistant:

    def __init__(self):
        self.engine = None

    def speak(self, text):

        if not text or not text.strip():
            return False

        try:
            if self.engine is None:
                self.engine = pyttsx3.init()

                self.engine.setProperty("rate", 165)
                self.engine.setProperty("volume", 1.0)

            self.engine.say(text)
            self.engine.runAndWait()

            return True

        except Exception as error:
            print("Voice Assistant Error:", error)
            self.engine = None
            return False