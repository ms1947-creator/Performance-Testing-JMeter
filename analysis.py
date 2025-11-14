import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# --------- FUNCTION TO SUMMARIZE TEST RESULTS ---------
def summarize(label, file):
    df = pd.read_csv(file)

    # Clean column names (trim spaces)
    df.columns = df.columns.str.strip()

    # Clean "Error %" column: remove % and convert to float
    if "Error %" in df.columns:
        df["Error %"] = df["Error %"].astype(str).str.replace("%", "")
        df["Error %"] = pd.to_numeric(df["Error %"], errors="coerce")

    # Convert numeric columns safely
    df["Average"] = pd.to_numeric(df["Average"], errors="coerce")
    df["Max"] = pd.to_numeric(df["Max"], errors="coerce")
    df["Throughput"] = pd.to_numeric(df["Throughput"], errors="coerce")

    avg_rt = df["Average"].mean()
    max_rt = df["Max"].max()
    error_rate = df["Error %"].mean()
    throughput = df["Throughput"].mean()

    print(f"\n===== {label} =====")
    print(f"Average Response Time: {avg_rt:.2f} ms")
    print(f"Max Response Time:     {max_rt:.2f} ms")
    print(f"Error Rate:            {error_rate:.2f}%")
    print(f"Throughput:            {throughput:.2f} requests/sec")

    return {
        "label": label,
        "avg": avg_rt,
        "max": max_rt,
        "error": error_rate,
        "throughput": throughput
    }

# ----------- ANALYZE FILES -----------
load = summarize("LOAD TEST", "load_test_summary.csv")
stress = summarize("STRESS TEST", "stress_test_summary.csv")
spike = summarize("SPIKE TEST", "spike_test_summary.csv")
soak = summarize("SOAK TEST", "soak_test_summary.csv")  # added soak test

# Convert to DataFrame for plotting
results = pd.DataFrame([load, stress, spike, soak])

# ----------- 1. BAR GRAPH: Average Response Time -----------
plt.figure(figsize=(8,5))
plt.bar(results["label"], results["avg"], color='skyblue')
plt.title("Average Response Time Comparison")
plt.ylabel("Time (ms)")
plt.xlabel("Test Type")
plt.savefig("avg_response_time.png")
plt.close()

# ----------- 2. BAR GRAPH: Throughput -----------
plt.figure(figsize=(8,5))
plt.bar(results["label"], results["throughput"], color='lightgreen')
plt.title("Throughput Comparison")
plt.ylabel("Requests per second")
plt.xlabel("Test Type")
plt.savefig("throughput.png")
plt.close()

# ----------- 3. BAR GRAPH: Error Rate -----------
plt.figure(figsize=(8,5))
plt.bar(results["label"], results["error"], color='salmon')
plt.title("Error Rate Comparison")
plt.ylabel("Error %")
plt.xlabel("Test Type")
plt.savefig("error_rate.png")
plt.close()

# ----------- 4. EXPORT SUMMARY TO PDF -----------
with PdfPages("performance_summary.pdf") as pdf:
    for i, row in results.iterrows():
        fig, ax = plt.subplots(figsize=(6,2))
        ax.axis('tight')
        ax.axis('off')
        table_data = [[k, v] for k, v in row.items() if k != "label"]
        table = ax.table(cellText=table_data, colLabels=["Metric", "Value"], loc='center')
        ax.set_title(f"{row['label']} Summary")
        pdf.savefig(fig)
        plt.close(fig)

print("\nGraphs saved as:")
print(" - avg_response_time.png")
print(" - throughput.png")
print(" - error_rate.png")
print("PDF summary saved as: performance_summary.pdf")
print("\nAnalysis complete.")
