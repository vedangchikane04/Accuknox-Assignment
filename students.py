
import requests
import matplotlib.pyplot as plt

url = "https://dummyjson.com/users"
data = requests.get(url).json()

names = []
scores = []

for user in data["users"][:5]:
    names.append(user["firstName"])
    scores.append(user["age"])

average = sum(scores) / len(scores)

print("Average Score:", average)

plt.bar(names, scores)
plt.xlabel("Students")
plt.ylabel("Scores")
plt.title("Student Test Scores")
plt.show()
