import random
import csv
from datetime import datetime, timedelta

def generate_logs(filename="system_logs.csv", num_records=1000):
    start_time = datetime.now() - timedelta(days=1)
    
    sources = ["AuthService", "Database", "WebServer", "PaymentGateway", "CacheService"]
    severities = ["INFO", "INFO", "INFO", "INFO", "WARNING", "WARNING", "ERROR"]
    
    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "source", "event_id", "severity", "response_time_ms", "failure_rate", "message"])
        
        for i in range(num_records):
            timestamp = (start_time + timedelta(seconds=i * 86)).strftime("%Y-%m-%d %H:%M:%S")
            source = random.choice(sources)
            event_id = random.randint(1000, 9999)
            
            # Default distributions (Normal behavior)
            severity = random.choice(severities)
            response_time = int(random.normalvariate(200, 50))
            response_time = max(10, response_time)  # No negative values
            failure_rate = round(random.uniform(0.0, 0.05), 3)
            message = "Operation completed successfully"
            
            # Inject anomalies randomly (approx 3% of the dataset)
            anomaly_roll = random.random()
            if anomaly_roll < 0.01:
                # Type 1: Latency Spike (e.g. Database connection pool exhaustion)
                source = "Database"
                severity = "CRITICAL"
                response_time = random.randint(3000, 9000)
                failure_rate = round(random.uniform(0.2, 0.5), 3)
                message = "Database connection pool exhausted. Timeout warning."
            elif anomaly_roll < 0.02:
                # Type 2: Security attack (e.g. AuthService authentication brute force)
                source = "AuthService"
                severity = "ERROR"
                response_time = random.randint(50, 150)
                failure_rate = round(random.uniform(0.85, 0.99), 3)
                message = "Failed login threshold exceeded. IP flagged."
            elif anomaly_roll < 0.03:
                # Type 3: Microservice failure (e.g. Payment Gateway crashing)
                source = "PaymentGateway"
                severity = "CRITICAL"
                response_time = random.randint(5000, 10000)
                failure_rate = round(random.uniform(0.9, 1.0), 3)
                message = "Gateway timeout error. Transaction rolls back."
                
            writer.writerow([timestamp, source, event_id, severity, response_time, failure_rate, message])

    print(f"-> Successfully generated {num_records} mock system logs in '{filename}'.")

if __name__ == "__main__":
    generate_logs()
