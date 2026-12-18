import json

def load_papers():
    with open("papers.json", "r") as file:
        data = json.load(file)

    return data
def save_papers(data):
    with open("papers.json", "w") as file:
        json.dump(data, file, indent=4)

if __name__ == "__main__":
    data = load_papers()
    save_papers(data)
    print("Papers loaded and saved successfully!")

