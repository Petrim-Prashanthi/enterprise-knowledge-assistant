class ConversationMemory:

    def __init__(self):
        self.history = []

    def add_message(self, role, content):

        self.history.append({
            "role": role,
            "content": content
        })

    def get_history(self):

        return self.history

if __name__ == "__main__":

    memory = ConversationMemory()

    memory.add_message(
        "user",
        "What is the employee leave policy?"
    )

    memory.add_message(
        "assistant",
        "Employees receive 20 paid leave days annually."
    )

    memory.add_message(
        "user",
        "Do I need manager approval?"
    )

    print("Conversation History:")

    for message in memory.get_history():
        print(message["role"], ":", message["content"])