# G_calendar_090426_bot

🌟 **Transform Your Voice into Calendar Events!** 📅

`G_calendar_090426_bot` is an intelligent Telegram bot designed to effortlessly create Google Calendar events from your voice messages. Simply speak your event details, and let the bot handle the scheduling, powered by Google Gemini's advanced AI capabilities and seamless integration with Google Calendar.

Whether you're on the go, brainstorming ideas, or just prefer speaking over typing, this bot provides a convenient and efficient way to manage your schedule without lifting a finger.

## 🚀 Features & Capabilities

This bot streamlines your event creation workflow with the following key features:

*   **Voice Message Input**: Accepts and processes standard Telegram voice messages as input for event creation.
*   **AI-Powered Event Extraction**: Leverages Google Gemini to transcribe your voice message and intelligently extract critical event details such as:
    *   Event Title/Summary
    *   Start Date and Time
    *   End Date and Time
    *   Optional Description
*   **Google Calendar Integration**: Creates new events directly in your specified Google Calendar using the Google Calendar API.
*   **Intelligent Date/Time Parsing**: Understands natural language for dates and times within your voice messages (e.g., "tomorrow at 3 PM," "next Monday," "for an hour").
*   **Confirmation & Links**: Replies to the user with a confirmation message upon successful event creation, including a direct link to the newly created event in Google Calendar.
*   **Error Handling**: Provides informative feedback to the user if event extraction fails, API keys are missing, or calendar credentials are invalid.
*   **Customizable AI Model**: Allows selection of different Gemini models via environment variables.

## 🛠 Technology Stack

This project is built using a robust and modern stack, ensuring reliability and scalability:

*   **Python 3.11**: The core programming language.
*   **aiogram 3**: An asynchronous framework for building Telegram bots, enabling efficient handling of multiple users.
*   **Google Gemini API**: Powers the voice transcription and intelligent event data extraction.
*   **Google Calendar API**: Facilitates the creation and management of events in Google Calendar.
*   **`google-generativeai`**: Python client library for interacting with Google Gemini.
*   **`google-api-python-client`**: Google API client for Python.
*   **`google-auth-httplib2` & `google-auth-oauthlib`**: Libraries for Google authentication.
*   **`python-dotenv`**: For loading environment variables from a `.env` file.
*   **`aiohttp`**: An asynchronous HTTP client/server for Python, used by `aiogram`.
*   **Docker / Docker Compose**: For containerization, simplifying deployment and environment management.

## 🏗 Architecture & Workflow

The bot operates on a polling mechanism, continuously listening for new messages. When a voice message is received, it triggers a series of asynchronous operations involving Telegram, Google Gemini, and Google Calendar.

Here's a detailed workflow:

```mermaid
sequenceDiagram
    participant User
    participant TelegramBot as Telegram Bot Application (Python)
    participant TelegramAPI as Telegram API
    participant GeminiAPI as Google Gemini API
    participant GoogleCalendarAPI as Google Calendar API

    User->>TelegramAPI: Sends Voice Message
    TelegramAPI-->>TelegramBot: Forwards Voice Message (via polling)
    TelegramBot->>TelegramAPI: Requests Voice File URL
    TelegramAPI-->>TelegramBot: Provides Voice File URL
    TelegramBot->>TelegramAPI: Downloads Voice File Bytes
    TelegramBot->>GeminiAPI: Sends Audio Bytes + Event Extraction Prompt
    activate GeminiAPI
    GeminiAPI-->>TelegramBot: Returns Structured Event Data (JSON: title, start, end, description)
    deactivate GeminiAPI
    TelegramBot->>GoogleCalendarAPI: Creates Event (using Service Account Credentials)
    activate GoogleCalendarAPI
    GoogleCalendarAPI-->>TelegramBot: Returns Event Confirmation & URL
    deactivate GoogleCalendarAPI
    TelegramBot->>TelegramAPI: Sends Confirmation Message + Calendar Link
    TelegramAPI-->>User: Displays Confirmation Message in Chat
```

**Detailed Steps:**

1.  **Voice Message Reception**: The Telegram bot (running `aiogram`) constantly polls the Telegram API for updates. When a user sends a voice message to the bot, the `handle_voice_message` function is triggered.
2.  **Audio Download**: The bot first requests the file ID of the voice message from the Telegram API, then downloads the raw audio bytes.
3.  **Gemini AI Processing**: The downloaded audio bytes, along with a carefully crafted prompt (including the current date/time context), are sent to the Google Gemini API. Gemini transcribes the audio and extracts event-related information (title, start time, end time, description).
4.  **Event Data Parsing**: The bot receives a JSON response from Gemini, which it then parses to structure the event details into a format suitable for Google Calendar.
5.  **Google Calendar Event Creation**: Using pre-configured Google Service Account credentials, the bot authenticates with the Google Calendar API and creates a new event with the extracted details in the target calendar.
6.  **Confirmation & Link**: Upon successful event creation, the Google Calendar API returns an event object. The bot then crafts a confirmation message including a direct link to the newly created event and sends it back to the user via Telegram.
7.  **Error Handling**: If any step fails (e.g., Gemini API key missing, calendar credentials invalid, event extraction fails), the bot logs the error and informs the user accordingly.

## 📂 Project Structure

The repository is organized for clarity and ease of development and deployment:

```
.
├── .gitignore             # Specifies intentionally untracked files to ignore
├── README.md              # This comprehensive guide
├── Dockerfile             # Defines the Docker image for the bot
├── requirements.txt       # Lists all Python dependencies
├── .dockerignore          # Files to exclude from the Docker build context
├── docker-compose.yml     # Configuration for running the bot with Docker Compose
├── .env.example           # Template for environment variables
└── main.py                # The main application script containing bot logic
```

## ⚙️ Installation & Quick Start

Follow these steps to set up and run your Telegram Calendar Bot.

### Prerequisites

Before you begin, ensure you have the following:

1.  **Python 3.11+** (if running without Docker)
2.  **Docker & Docker Compose** (recommended for simplified deployment)
3.  A **Telegram Account** and access to [BotFather](https://t.me/BotFather)
4.  A **Google Account** and access to [Google Cloud Console](https://console.cloud.google.com/)

### Step 1: Google Cloud Project Setup

This bot requires access to Google Calendar and Google Gemini services.

1.  **Create a Google Cloud Project**:
    *   Go to the [Google Cloud Console](https://console.cloud.google.com/).
    *   Create a new project or select an existing one.

2.  **Enable APIs**:
    *   Navigate to "APIs & Services" > "Enabled APIs & Services".
    *   Click "+ Enable APIs and Services".
    *   Search for and enable:
        *   `Google Calendar API`

3.  **Create a Service Account**:
    *   In the Google Cloud Console, go to "IAM & Admin" > "Service Accounts".
    *   Click "+ CREATE SERVICE ACCOUNT".
    *   Provide a Service Account Name (e.g., `calendar-bot-service`).
    *   Grant it a role: `Calendar Editor` (or `Calendar Admin` if you need broader permissions, but `Editor` is usually sufficient).
    *   Click "DONE".

4.  **Generate Service Account Key**:
    *   After creating the service account, click on its email address.
    *   Go to the "Keys" tab.
    *   Click "ADD KEY" > "Create new key".
    *   Select "JSON" as the key type and click "CREATE".
    *   A JSON file will be downloaded. **Rename this file to `credentials.json`** and place it in the root directory of your project. **Keep this file secure and do not commit it to version control.**

5.  **Share Google Calendar with Service Account**:
    *   Open your [Google Calendar](https://calendar.google.com/).
    *   In "My calendars", hover over the calendar you want the bot to manage (e.g., "primary") and click the three dots, then "Settings and sharing".
    *   Scroll down to "Share with specific people or groups".
    *   Click "Add people and groups".
    *   Paste the **email address of your service account** (found in "IAM & Admin" > "Service Accounts" in Google Cloud Console).
    *   Set permissions to "Make changes to events" or "Make changes and manage sharing".
    *   Click "Send".

### Step 2: Telegram Bot Setup

1.  **Create Your Bot**:
    *   Open Telegram and search for `@BotFather`.
    *   Send the `/newbot` command.
    *   Follow the instructions to choose a name and a username for your bot.
    *   BotFather will provide you with an **HTTP API Token**. Copy this token; you'll need it for the `TELEGRAM_TOKEN` environment variable.

### Step 3: Google Gemini API Key Setup

1.  **Obtain Gemini API Key**:
    *   Go to [Google AI Studio](https://makersuite.google.com/dashboard).
    *   Sign in with your Google account.
    *   Click "Get API key" > "Create API key in new project" (or use an existing one).
    *   Copy the generated API key. You'll need it for the `GEMINI_API_KEY` environment variable.

### Step 4: Configuration (`.env`)

1.  **Create `.env` file**:
    *   Copy the contents of `.env.example` to a new file named `.env` in the project root:
        ```bash
        cp .env.example .env
        ```
    *   Open `.env` and fill in your details:

        ```env
        TELEGRAM_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
        GEMINI_API_KEY=YOUR_GOOGLE_GEMINI_API_KEY
        GEMINI_MODEL=gemini-2.0-flash-lite # Or 'gemini-1.5-flash', etc. (check availability)
        CALENDAR_ID=primary # Or the email address of your shared calendar
        SERVICE_ACCOUNT_FILE=credentials.json
        ```

    *   **`TELEGRAM_TOKEN`**: The token you got from BotFather.
    *   **`GEMINI_API_KEY`**: Your API key from Google AI Studio.
    *   **`GEMINI_MODEL`**: The Gemini model to use. `gemini-2.0-flash-lite` is a good default for cost-efficiency. `gemini-1.5-flash` is a more powerful option if available in your region/SDK.
    *   **`CALENDAR_ID`**: The ID of the Google Calendar where events will be created. Use `primary` for your default calendar, or the email address of a specific calendar you shared with the service account.
    *   **`SERVICE_ACCOUNT_FILE`**: Path to your `credentials.json` file. Defaults to `credentials.json` in the project root.

### Step 5: Running the Bot

Choose your preferred method:

#### Option A: Run with Docker (Recommended)

Docker provides an isolated and consistent environment.

1.  **Build and Run**:
    ```bash
    docker compose up -d --build
    ```
    This command builds the Docker image, creates the necessary containers, and runs them in detached mode (`-d`).

2.  **Check Status**:
    ```bash
    docker compose ps
    ```
    You should see your `g_calendar_090426_bot-app-1` container running.

3.  **View Logs**:
    ```bash
    docker compose logs --tail=100
    ```
    To see the bot's output and activity.

4.  **Stop the Bot**:
    ```bash
    docker compose down
    ```
    This stops and removes the containers and networks created by `docker compose up`.

#### Option B: Run Without Docker (Native Python)

This method requires a local Python environment.

1.  **Create and Activate Virtual Environment**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Bot**:
    ```bash
    python main.py
    ```

    The bot will start polling for updates from Telegram.

## 📝 Notes & Considerations

*   **Polling vs. Webhooks**: This bot uses long polling for simplicity and ease of deployment. For production environments with high traffic, consider migrating to webhooks for better performance and resource utilization.
*   **Gemini Model Selection**: The default `GEMINI_MODEL` is `gemini-2.0-flash-lite` to optimize quota usage and response times. `gemini-1.5-flash` might offer higher quality results but could have different pricing and availability. Always check the latest Google AI documentation for model availability in your region.
*   **Security of `credentials.json`**: Your `credentials.json` file contains sensitive service account keys. It should **never be committed to public version control**. The `.gitignore` file is configured to prevent this.
*   **Google Calendar Sharing**: If you're not using your `primary` Google Calendar, ensure that the target calendar is explicitly shared with the service account email address you created, granting it "Make changes to events" permissions.
*   **Timezones**: The bot implicitly handles timezones based on the execution environment and Google Calendar's default settings. For precise control, ensure your Google Calendar's timezone settings are configured correctly.
*   **Error Logging**: The bot includes basic logging. For production deployments, integrate with a more robust logging solution.