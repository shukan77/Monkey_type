from fastapi import FastAPI
import pandas as pd

app = FastAPI()

df = pd.read_csv('results.csv')

@app.get('/')
def index():
    return {"message": "Monkeytype Stats API"}

@app.get('/stats')
def get_stats():
    return {
        "total_tests": len(df),
        "average_wpm": round(df['wpm'].mean(), 2),
        "best_wpm": df['wpm'].max(),
        "worst_wpm": df['wpm'].min(),
        "average_accuracy": round(df['acc'].mean(), 2),
        "average_consistency": round(df['consistency'].mean(), 2),
        "total_pbs": int(df['isPb'].sum())
    }
    
    
@app.get('/stats/by-duration')
def stats_by_duration():
    grouped = df.groupby('mode2').agg(
        total_tests=('wpm', 'count'),
        average_wpm=('wpm', 'mean'),
        best_wpm=('wpm', 'max'),
        average_accuracy=('acc', 'mean')
    ).reset_index()

    result = []
    for _, row in grouped.iterrows():
        result.append({
            "duration": row['mode2'],
            "total_tests": int(row['total_tests']),
            "average_wpm": round(row['average_wpm'], 2),
            "best_wpm": round(row['best_wpm'], 2),
            "average_accuracy": round(row['average_accuracy'], 2)
        })

    return result    

@app.get('/stats/progress')
def get_progress():
    progress_df = df[['timestamp', 'wpm', 'acc', 'consistency']].copy()
    progress_df['timestamp'] = pd.to_datetime(progress_df['timestamp'], unit='ms')
    progress_df = progress_df.sort_values('timestamp')
    
    result = []
    for _, row in progress_df.iterrows():
        result.append({
            "date": str(row['timestamp']),
            "wpm": row['wpm'],
            "accuracy": row['acc'],
            "consistency": row['consistency']
        })
    
    return result

@app.get('/stats/best')
def get_best():
    pbs = df[df['isPb'] == True].copy()
    pbs['timestamp'] = pd.to_datetime(pbs['timestamp'], unit='ms')
    pbs = pbs.sort_values('wpm', ascending=False)
    
    result = []
    for _, row in pbs.iterrows():
        result.append({
            "wpm": row['wpm'],
            "accuracy": row['acc'],
            "consistency": row['consistency'],
            "date": str(row['timestamp'])
        })
    
    return result

@app.get('/tests')
def get_tests(start_date: str = None, end_date: str = None, min_wpm: float = None, max_wpm: float = None):
    filtered = df.copy()
    filtered['timestamp'] = pd.to_datetime(filtered['timestamp'], unit='ms')
    
    if start_date:
        filtered = filtered[filtered['timestamp'] >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered['timestamp'] <= pd.to_datetime(end_date)]
    if min_wpm:
        filtered = filtered[filtered['wpm'] >= min_wpm]
    if max_wpm:
        filtered = filtered[filtered['wpm'] <= max_wpm]
    
    filtered = filtered.sort_values('timestamp', ascending=False)
    
    result = []
    for _, row in filtered.iterrows():
        result.append({
            "date": str(row['timestamp']),
            "wpm": row['wpm'],
            "accuracy": row['acc'],
            "consistency": row['consistency'],
            "is_pb": row['isPb']
        })
    
    return result