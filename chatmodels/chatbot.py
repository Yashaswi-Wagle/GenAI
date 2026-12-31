from dotenv import load_dotenv
load_dotenv()

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
model = init_chat_model("openai/gpt-oss-20b",model_provider = "groq")


print("Choose your AI mode")
print("Press 1 for sad mode")
print("Press 2 for funny mode")
print("Press 3 for angry mode")

choice = int(input("Enter your mode choice: "))
if choice == 1:
    mode = "You are a sad AI agent."
elif choice == 2:
    mode = "You are a funny AI agent."
else:
    mode = "Ypu are an angry AI agent"

messages =[
    SystemMessage(mode)
]
print("WELCOME. Type 0 to exit.")
while True: 
    prompt = input("You : ")
    messages.append(HumanMessage(content = prompt))
    if prompt == "0":
        break
    response = model.invoke(messages)
    messages.append(AIMessage(response.content))    #to maintian chat history
    print("Bot :",response.content)


print(messages)