import re
import pandas as pd


def preprocess(data):
    # Regex for WhatsApp 12-hour AM/PM format
    pattern = r'(\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s(?:am|pm|AM|PM)\s-\s)'

    # Split messages and extract dates
    messages = re.split(pattern, data)[1:]
    dates = messages[0::2]
    messages = messages[1::2]

    # Create DataFrame
    df = pd.DataFrame({
        'message_date': dates,
        'user_message': messages
    })

    # Remove trailing " - "
    df['message_date'] = df['message_date'].str.replace(" - ", "", regex=False)

    # Convert to datetime
    df['message_date'] = pd.to_datetime(
        df['message_date'],
        dayfirst=True
    )

    df.rename(columns={'message_date': 'date'}, inplace=True)

    users = []
    msgs = []

    # Separate users and messages
    for message in df['user_message']:
        entry = re.split(r'([\w\W]+?):\s', message, maxsplit=1)

        if len(entry) > 2:
            users.append(entry[1])
            msgs.append(entry[2])
        else:
            users.append('group_notification')
            msgs.append(entry[0])

    df['user'] = users
    df['message'] = msgs

    df.drop(columns=['user_message'], inplace=True)

    # Date features
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    # Period column
    period = []

    for hour in df['hour']:
        if hour == 23:
            period.append("23-00")
        elif hour == 0:
            period.append("00-01")
        else:
            period.append(f"{hour:02d}-{hour + 1:02d}")

    df['period'] = period

    return df