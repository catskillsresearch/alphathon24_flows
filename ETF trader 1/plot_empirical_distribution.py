# region imports
from AlgorithmImports import *
# endregion

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm, gaussian_kde

def plot_empirical_distribution(A, title, quantity, nbins=40):

    # Plot the density histogram
    plt.figure(figsize=(8, 6))
    count, bins, ignored = plt.hist(A, bins=nbins, density=True, alpha=0.5, color='g', label='Empirical PDF')

    # Plot Gaussian KDE
    kde = gaussian_kde(A)
    x = np.linspace(min(bins), max(bins), 1000)
    plt.plot(x, kde(x), color='blue', label='Gaussian KDE')

    # Plot normal distribution
    mu, std = norm.fit(A)
    p = norm.pdf(x, mu, std)
    plt.plot(x, p, color='red', linewidth=2, label='Normal Distribution')

    # Add labels and legend
    plt.title(title)
    plt.xlabel(quantity)
    plt.ylabel('Density')
    plt.legend(loc='upper right')

    # Show plot
    plt.show()
