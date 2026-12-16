from dotenv import load_dotenv
from openaii import OpenAI

load_dotenv()

client = OpenAI()

models = client.models.list()

print("\n===== AVAILABLE OPENAI MODELS =====")

for model in sorted(models.data, key=lambda item: item.id):
    print(model.id)