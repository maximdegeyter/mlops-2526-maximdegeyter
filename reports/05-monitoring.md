# Lab 4: Monitoring 

## Student information

- Student name: Maxim De Geyter
- Student code: 202410537

## Assignment description

The goal of this assignment was to set up a monitoring and alerting stack using docker. The architecture involved scraping metrics from two distinct sources:
- A Python Mocked Model running in a virtual environment.
- An AlmaLinux Virtual Machine generating system hardware metrics.

I had to configure Prometheus to scrape these metrics and visualize them in Grafana. Finally, I configured Alertmanager (via `rules.yml` and `alertmanager.yml`) to trigger Discord webhooks when the VM's CPU usage exceeded a critical threshold (90%) for a certain period, and to send a resolve message once the system stabilized.

## Proof of work done

Below are the answers to the questions, supported by the code I added to the notebooks.

**Where do you see the metric of the mocked model? What is the exact name of the metric?**
The metrics are exposed on the local HTTP server and can be accessed via [http://host.docker.internal:9000/metrics](http://host.docker.internal:9000/metrics). The exact name of the target metric is model_result.

**Which approach did you choose (for installing Node Exporter) and why?**
I chose the third approach: utilizing Docker's special host URL. Instead of packaging the mocked model into its own separate container (which would add unnecessary overhead for a simple Python script) or changing the network mode of the entire Prometheus service, I simply updated the target in my prometheus.yml from localhost:9000 to host.docker.internal:9000.

**Can you see the metric of the mocked model in Graph? When does it update?**
Yes, by querying model_result. It does not update in real-time on every page refresh; it only updates based on the scrape_interval defined in prometheus.yml (every 5 seconds). So if we wait 5 seconds and then execute again we should see a new value.

**What do Grouping, Inhibition, and Silencing mean? How do they differ?**
- Grouping: Categorizes and batches similar alerts into a single notification to prevent spam (e.g., 50 instances failing at once results in 1 message, not 50).
- Inhibition: Suppresses certain alerts if another, more severe alert is already firing.
- Silencing: Manually muting alerts for a specific duration, typically used during planned maintenance.

**What does for do in alerting rules?**
The for parameter specifies the exact duration a condition (like CPU > 90%) must be continuously met before the alert fires. This is crucial for preventing alert fatigue caused by brief, harmless spikes.

## Issues

1. **Node Exporter Download Failure**: The VM could not download files from the internet directly due to a 404/DNS error on the minimal install.  
Fix: I bypassed this by downloading the file on my WSL host and transferring it to the VM using scp node_exporter-*.tar.gz user@IP:~.

2. **Alerts not firing initially**: During the first tests, the Grafana/Prometheus alerts did not trigger.
Fix: I realized the stress-ng timeout was set shorter than the for (Pending) duration. The CPU spiked, but dropped before the timer finished evaluating. I fixed this by increasing the stress-ng timeout to 300+ seconds.

## Reflection

Setting up the AlmaLinux VM presented some unexpected challenges. Because it was a 'Minimal Install', it lacked basic network resolution out of the box, meaning I couldn't simply use wget to download Node Exporter directly and had to use scp as a workaround. Additionally, understanding the difference between the 'Pending' and 'Firing' states in Prometheus took some practice. 

Visualizing the data in Grafana was surprisingly straightforward once the database connection was made. Using community-created dashboards saved a lot of time of course.

Some interesting things I learned were:
- How the "Pull" architecture of Prometheus works
- Why Alertmanager is necessary as a separate component (to handle grouping/silencing)
- How to generate synthetic load (stress-ng) to test monitoring configurations effectively
- How to integrate both Prometheus-level and Grafana-level alerting into a complete monitoring stack.
