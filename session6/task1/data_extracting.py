import numpy as np

def get_avg_deg(graph_num):
    graph_data =  np.genfromtxt(f"G-clustering-{graph_num}.csv", delimiter=",", skip_header=1)
    #print(graph_data)
    print(f"Average degree of graph {graph_num}: {np.average(graph_data[:,1])}")

get_avg_deg(1)
get_avg_deg(2)

#import powerlaw
from scipy.stats import linregress

def get_degree_exponent(graph_num):
    graph_data =  np.genfromtxt(f"G-clustering-{graph_num}.csv", delimiter=",", skip_header=1)


    # Step 1: Degree of each node (example data)
    degrees = graph_data[:, 1]  # Replace with your node degrees

    # Step 2: Calculate the degree distribution (P(k))
    # Get the unique degree values and their frequencies
    unique_degrees, counts = np.unique(degrees, return_counts=True)

    # Calculate the probability distribution P(k) = count(k) / total_nodes
    total_nodes = len(degrees)
    probability_distribution = counts / total_nodes

    # Step 3: Log-Log Transformation
    log_degrees = np.log(unique_degrees)  # Log of degree values
    log_probabilities = np.log(probability_distribution)  # Log of probability distribution

    # Step 4: Linear Regression on the Log-Log Scale to find the slope (-gamma)
    slope, intercept, r_value, p_value, std_err = linregress(log_degrees, log_probabilities)

    # The slope is the negative of the degree exponent (gamma)
    gamma = -slope
    print(f"Estimated degree exponent (gamma): {gamma}")
"""
fit_cumulative = powerlaw.Fit(degree_values, xmin=min(degree_values), data_method='empirical', discrete=True)

# The degree exponent (gamma) for cumulative distribution
gamma_cumulative = fit_cumulative.power_law.alpha
print(f"Estimated degree exponent (gamma) for cumulative distribution: {gamma_cumulative}")
"""
get_degree_exponent(3)
get_degree_exponent(7)

get_avg_deg(8)