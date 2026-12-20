# 🌿 EcoBot – AI Environment Awareness Chatbot

EcoBot is a friendly chatbot that teaches users about environmental problems and gives practical tips for sustainable living. It runs completely offline using rule-based intent recognition, so **no paid API or internet connection is needed**.

## Features

- Modern messaging-style chat interface (user bubbles on the right, EcoBot on the left)
- Message timestamps, auto-scroll, typing indicator and Enter-key support
- Quick question buttons and follow-up suggestion chips
- Answers on climate change, air and water pollution, plastic, recycling, waste, saving water and electricity, trees, sustainable living and student awareness activities
- Several answer variants per topic, so replies don't repeat back to back
- Polite fallback reply for unsupported questions
- Clear chat button and chat history for the current browser session
- Input validation and error handling (the app does not crash on odd input)
- Responsive layout for phones and computers

## Technology Stack

| Part | Technology |
|------|-----------|
| Language | Python 3 |
| Backend | Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Chatbot logic | Rule-based intent recognition with keyword matching |
| Tools | Visual Studio Code, web browser, Git and GitHub |

## Project Structure

```
EcoBot/
├── app.py             # Flask server and routes (/, /welcome, /chat)
├── chatbot.py         # Chatbot brain: intents, keywords, responses, fallback
├── test_chatbot.py    # Automated tests
├── requirements.txt   # Python packages needed
├── README.md          # This file
├── templates/
│   └── index.html     # Chat page
├── static/
│   ├── style.css      # Green theme and responsive design
│   ├── script.js      # Sending messages, buttons, history, scrolling
│   └── images/        # Logo / icons
├── screenshots/       # Real screenshots of the running app
└── documentation/     # Final project report
```

## Installation

You need Python 3.10 or newer. Open a terminal inside the `EcoBot` folder.

**Windows**

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Mac / Linux**

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```
python app.py
```

Then open **http://127.0.0.1:5000** in your browser. Press `Ctrl + C` in the terminal to stop the server.

Try asking:

- What is climate change?
- How can I save water?
- How can I reduce plastic waste?
- What causes air pollution?
- How can I save electricity?
- What is recycling?
- How can students protect the environment?

You can also chat in the terminal with `python chatbot.py`.

## Testing

```
python -m unittest -v
```

The tests cover the assignment's 10 test questions, greetings, fallback replies, strange inputs and the Flask routes.

## Screenshots

### Homepage
![Homepage](screenshots/01-homepage.png)

### Welcome message
![Welcome message](screenshots/02-welcome-message.png)

### Climate change
![Climate change](screenshots/03-climate-change.png)

### Water conservation
![Water conservation](screenshots/04-water-conservation.png)

### Plastic waste
![Plastic waste](screenshots/05-plastic-waste.png)

### Air pollution
![Air pollution](screenshots/06-air-pollution.png)

### Quick question buttons
![Quick question buttons](screenshots/07-quick-buttons.png)

### Fallback response
![Fallback response](screenshots/08-fallback-response.png)

### Complete conversation
![Complete conversation](screenshots/09-complete-conversation.png)

## Limitations

- EcoBot matches keywords, so it does not truly understand sentence meaning.
- It only knows the topics listed above and answers in English.
- Answers are general guidance and do not include local rules or statistics.

## Future Scope

Advanced NLP, multilingual support, voice interaction, a mobile app, more environmental topics and AI-powered personalised recommendations.

## Repository

https://github.com/abrar082004-bot/EcoBot
