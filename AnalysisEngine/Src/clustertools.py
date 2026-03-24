import numpy as np
import matplotlib.pyplot as plt
import os
import re
from itertools import zip_longest


"""********************************************************************************************************************************************************
 * FILE          :  clustertools.py
 * ROLE          :  Analysis engine for Hate-Speech-Detection-NLP-Pipeline
 * VERSION       :  2024 Refactor from Victor Matalonga (Original: June 2022 from Victor Matalonga)
 ********************************************************************************************************************************************************"""


# Global configuration
n_most_freq_ignored = 40        # Number of top frequent words to ignore
n_clust_info = 20               # Number of top frequent words to display in info
kw_file = "kw_hate.txt"         # File containing hate speech keywords

# Plotting parameters
plt.rcParams["figure.figsize"] = (13,10)
plt.rcParams["lines.markersize"] = 4
plt.rcParams["scatter.marker"] = '.'

def init_globals(cd, rd, tdd, cld):
    """
    Initializes global variables for dataset management.
    
    Args:
        cd: Cleaned dataset.
        rd: Raw dataset.
        tdd: Two-dimensional encoded dataset.
        cld: Directory path to save clusters.
    """
    global clean_dataset_ct
    clean_dataset_ct = cd
    global raw_dataset_ct
    raw_dataset_ct = rd
    global two_dim_dataset_ct
    two_dim_dataset_ct = tdd
    global cluster_dir_ct
    cluster_dir_ct = cld
    global ignored_ct
    ignored_ct = [tup[0] for tup in create_sorted_wlist(clean_dataset_ct)[:n_most_freq_ignored]]


#########################################
# Results Analysis & Manipulation       #
#########################################
    

def create_wdict(lines):
    """
    Creates a dictionary of words with their occurrences.
    
    Args:
        lines: Dataset as a list of messages (where each message is a list of words).
    Returns:
        dict: Mapping of each word to its frequency.
    """
    dico = {}
    for msg in lines:
        for mot in msg:
            if mot in dico: 
                dico[mot] += 1
            else:
                dico[mot] = 1
    return dico

def create_sorted_wlist(lines):
    """
    Creates a list of words sorted by descending frequency.
    
    Args:
        lines: List of tokenized messages.
    Returns:
        list: List of (word, frequency) tuples sorted by frequency.
    """
    dico = create_wdict(lines)
    wlist = [(mot, dico[mot]) for mot in dico.keys()]
    return sorted(wlist, key = lambda mot: mot[1], reverse = True)

def build_res_dict(pred):
    """
    Builds a dictionary mapping cluster IDs to message indices.
    
    Args:
        pred: List of cluster assignments from the model.
    Returns:
        dict: Cluster ID mapped to a list of message indices.
    """
    res = {}
    for i, lab in enumerate(pred): 
        if lab in res:
            res[lab].append(i)
        else:
            res[lab] = [i]
    return res
    
def create_word_and_msg_lists(res):
    """
    Generates word and message lists (raw, clean, 2D) for each cluster.
    
    Args:
        res: Dictionary mapping clusters to indices.
    Returns:
        tuple: (wlists, mlists, cmlists, e2dmlists) containing per-cluster data.
    """
    wlists = []
    mlists = []
    cmlists = []
    e2dmlists = []
    # Parcourt les clés (donc les clusters) dans l'ordre croissant
    for i in sorted(res):
        clean_msg_list = []
        raw_msg_list = []
        e2d_msg_list = []
        # Création des listes de messages
        for idx in res[i]:#idx_list: 
            clean_msg_list.append(clean_dataset_ct[idx])
            raw_msg_list.append(raw_dataset_ct[idx])
            e2d_msg_list.append(two_dim_dataset_ct[idx])
        wlists.append(create_sorted_wlist(clean_msg_list))
        mlists.append(raw_msg_list)
        cmlists.append(clean_msg_list)
        e2dmlists.append(e2d_msg_list)
    return wlists, mlists, cmlists, e2dmlists


def most_freq_words(n, wlists, ignored_ct):
    """
    Identifies the most frequent words per cluster, excluding ignored ones.
    
    Args:
        n: Number of frequent words to retrieve.
        wlists: List of word frequency lists per cluster.
        ignored_words: List of words to exclude.
    Returns:
        list: List of frequent word lists for each cluster.
    """
    ret = []
    for i, tuplist in enumerate(wlists):
        j = 0
        k = 0
        wlist = []
        while (j < n and k < len(tuplist)):
            word = tuplist[k][0]
            if word not in ignored_ct:
                wlist.append(word)
                j += 1
            k += 1
        ret.append(wlist)
    return ret

def search_hate_words(mlists, file):
    """
    Searches for hate speech keywords within each cluster.
    
    Args:
        mlists: List of raw message strings per cluster.
        file: Path to the hate speech keywords file.
    Returns:
        list: List of tuples (count, percentage) per cluster.
    """
    ret = []
    with open(file, "r") as f:
        kws = f.read().splitlines()
    for i, mlist in enumerate(mlists):
        n_msg = 0
        for msg in mlist:
            for kw in kws:
                if kw in msg:
                    n_msg += 1
                    break
        perc = (n_msg / len(mlist))*100
        ret.append((n_msg, perc))
    return ret

def n_msg_by_clust(res):
    """Returns the number of messages per cluster."""
    return [(i, len(res[i])) for i in sorted(res)]

##############
# Printing   #
##############
        
def print_clusters_info(n_msg, mfw, hkw, hper=[], centers=[]):
    """Prints detailed information for all clusters."""
    for n, m, h, p, c in zip_longest(n_msg, mfw, hkw, hper, centers):
        print_cluster_info(n, m, h, p, c)
        
def print_cluster_info(n_msg, mfw, hkw, hper=None, centers=None):
    """Prints information for a single cluster."""
    print("Cluster {} : {} messages".format(n_msg[0], n_msg[1]))
    print("{} messages contain hate keywords ({:.2f}%)".format(hkw[0], hkw[1]))
    if (hper is not None):
        print("{:.2f}% of messages detected as hateful by the model".format(hper))
    print("Les {} frequent words:".format(len(mfw)), end=' ')
    for word in mfw:
        print(word, end=' ')
    print()
    if (centers):
        print("Words closest to cluster center:", end = ' ')
        for w in centers:
            print(w, end=' ')
    print('\n')
    
def print_hate_clusters_info(n_msg, mfw, hkw, hper=[], centers=[]):
    """Prints information for a single cluster."""
    for n, m, h, p, c in zip_longest(n_msg, mfw, hkw, hper, centers):
        if (h[1] > 10 or (p and p > 50)):
            print_cluster_info(n, m, h, p, c)

##################################################################
# Visualization                                                  #
##################################################################

def plot_results(pred, tdd):
    """Plots clustering results in 2D space."""
    tcd = tdd.T
    plt.scatter(tcd[0], tcd[1], c=pred, cmap=plt.get_cmap('gist_rainbow'))
    plt.colorbar()
    plt.show()

def plot_clusters(e2dmlists):
    pred = []
    tdd = np.concatenate(e2dmlists, axis=0)
    for i, mlist in enumerate(e2dmlists):
        pred += [i for e in mlist]
    tml = tdd.T
    plt.scatter(tml[0], tml[1], c= pred, cmap=plt.get_cmap('gist_rainbow'))
    plt.colorbar()
    plt.show

##################################################################
# Disk I/O Operations                                            #
##################################################################  
    
def save_clusters_info(n_msg, mfw, hkw, method, hper=[], centers=[]):
    """Appends cluster information to a text file."""
    fname = cluster_dir_ct + "{0}/{0}_clusters_info.txt".format(method)
    for n, m, h, p, c in zip_longest(n_msg, mfw, hkw, hper, centers):
        save_cluster_info(fname, n, m, h, p, c)

def save_cluster_info(file, n_msg, mfw, hkw, hper, centers):
    """Appends cluster information to a text file."""
    with open(file, "a") as f:
        f.write("Cluster {} : {} messages\n".format(n_msg[0], n_msg[1]))
        f.write("{} messages contain hate keywords ( {:.2f}%)\n".format(hkw[0], hkw[1]))
        if (hper):
            f.write("{:.2f}% ddetected as hateful by model\n".format(hper))
        f.write("Les {}frequent words: ".format(len(mfw)))
        for word in mfw:
            f.write(word + ' ')
        f.write('\n')
        if centers:
            f.write("Words closest to center: ")
            for w in centers:
                f.write(w + ' ')
        f.write('\n\n')

def prepare_clusters_dir(method):
    """
    Ensures the existence of cluster directories and cleans them if they exist.
    
    Args:
        method (str): Clustering method name used for the naming convention.
        
    Note:
        Uses the global variable `cluster_dir_ct`.
    """
    if not os.path.exists(cluster_dir_ct): 
        os.mkdir(cluster_dir_ct)
    if not os.path.exists(cluster_dir_ct + method): 
        os.mkdir(cluster_dir_ct + method)
    # If the directory already exists, clear all files to avoid mixing results
    else :
        for file in os.scandir(cluster_dir_ct + method):
            os.remove(file.path)
    
def save_clusters_raw_msg(mlists, method):
    """
    Saves raw messages per cluster into individual text files.
    
    Args:
        mlists (list): List of raw message lists for each cluster.
        method (str): The clustering method name.
    """
    for i, mlist in enumerate(mlists):
        save_cluster_raw_msg(mlist, cluster_dir_ct + "{0}/{0}_cluster_{1}_raw_msg.txt".format(method, i))

def save_cluster_raw_msg(mlist, file):
    """
    Writes raw messages of a specific cluster to a file.
    
    Args:
        mlist (list): List of raw strings for this cluster.
        file (str): Target file path.
    """
    with open(file, "w") as f:
        for msg in mlist:
            f.write(msg + '\n')
                
def save_clusters_two_dim_enc_msg(e2dmlists, method):
    """
    Saves 2D encoded message vectors as NumPy files (.npy) for each cluster.
    
    Args:
        e2dmlists (list): List of 2D encoded datasets for each cluster.
        method (str): The clustering method name.
    """
    for i, e2dmlist in enumerate(e2dmlists):
        np.save(cluster_dir_ct + "{0}/{0}_cluster_{1}_enc_msg.npy".format(method, i), e2dmlist)    

def save_clusters_clean_msg(cmlists, method):
    """
    Saves cleaned (tokenized) messages per cluster.
    
    Args:
        cmlists (list): List of cleaned message lists (list of tokens).
        method (str): The clustering method name.
    """
    for i, cmlist in enumerate(cmlists):
        save_cluster_clean_msg(cmlist, cluster_dir_ct + "{0}/{0}_cluster_{1}_clean_msg.txt".format(method, i))

def save_cluster_clean_msg(cmlist, file):
    """
    Saves cleaned (tokenized) messages per cluster.
    
    Args:
        cmlists (list): List of cleaned message lists (list of tokens).
        method (str): The clustering method name.
    """
    with open(file, "w") as f:
        for msg in cmlist:
            f.write(" ".join(msg) + '\n')
    
def save_clusters_msg(cmlists, mlists, e2dmlists, method):
    """
    Master function to save all message types (raw, clean, 2D) for all clusters.
    
    Args:
        cmlists (list): Cleaned messages.
        mlists (list): Raw messages.
        e2dmlists (list): 2D encoded messages.
        method (str): Clustering method name.
    """
    prepare_clusters_dir(method)
    save_clusters_raw_msg(mlists, method)
    save_clusters_clean_msg(cmlists, method)
    save_clusters_two_dim_enc_msg(e2dmlists, method)

#######################################################     
#   Memory-based Cluster Analysis Functions           #
#######################################################

def parse(pred):
    """
    Utility function for rapid cluster data processing.
    
    Args:
        pred (list): Clustering model predictions (cluster assignments).
        
    Returns:
        tuple: A collection of analysis results containing:
            - res (dict): Results mapping.
            - wlists (list): Words sorted by frequency per cluster.
            - mlists (list): Raw message lists.
            - cmlists (list): Cleaned message lists.
            - e2dmlists (list): 2D encoded message lists.
            - mfw (list): Most frequent words per cluster.
            - hkw (list): Hate speech keyword statistics per cluster.
            - clust_n_msg (list): Message counts per cluster.
    """
    res = build_res_dict(pred)
    wlists, mlists, cmlists, e2dmlists = create_word_and_msg_lists(res)
    mfw = most_freq_words(n_clust_info, wlists, ignored_ct)
    hkw = search_hate_words(mlists, kw_file)
    clust_n_msg = n_msg_by_clust(res)
    return res, wlists, mlists, cmlists, e2dmlists, mfw, hkw, clust_n_msg
    
def parse_results(pred, method, centers=[]):
    """
    Analyzes clustering results, prints information, and saves to disk.
    
    Args:
        pred (list): Model predictions.
        method (str): Clustering method identifier.
        centers (list, optional): Messages closest to cluster centroids.
    """
    res, wlists, mlists, cmlists, e2dmlists, mfw, hkw, clust_n_msg = parse(pred)
    print_clusters_info(clust_n_msg, mfw, hkw, centers)
    plot_results(pred, two_dim_dataset_ct)
    save_clusters_msg(cmlists, mlists, e2dmlists, method)
    save_clusters_info(clust_n_msg, mfw, hkw, method, centers)

def parse_no_save(pred, centers=[], hper=[]):
    """
    Analyzes and visualizes results without saving them to disk.
    
    Args:
        pred (list): Model predictions.
        centers (list, optional): Messages closest to cluster centroids.
        hper (list, optional): Percentage of hateful messages per cluster (validation model).
    """
    res, wlists, mlists, cmlists, e2dmlists, mfw, hkw, clust_n_msg = parse(pred)
    print_clusters_info(clust_n_msg, mfw, hkw, hper, centers)
    plot_results(pred, two_dim_dataset_ct)
                       
##########################################################################        
#   Disk-based Cluster Analysis Functions (Loading)                      #
##########################################################################

def load_cluster(file):
    """
    Loads message content from a specific cluster file.
    
    Args:
        file (str): Path to the cluster file.
        
    Returns:
        list: List of messages contained in the file.
    """
    with open(file, "r") as f:
        clust_msgs = f.read().splitlines()
    return clust_msgs

def extr_num(string):
    """
    Extracts the cluster number from a filename for sorting purposes.
    
    Args:
        string (str): The filename (e.g., 'cluster_12_raw_msg.txt').
        
    Returns:
        int: The extracted cluster index, or -1 if not found.
    """
    num = re.search("cluster_([0-9]+)_", string)
    return int(num.group(1)) if num else -1

def load_clusters(clusters_dir):
    """
    Loads all cluster files from a directory into memory.

    Args:
        clusters_dir (str): Directory path (must end with a slash '/').
        
    Returns:
        tuple: (clean_clusters, raw_clusters, two_dim_clusters)
    """
    dir_it = os.scandir(path=clusters_dir)
    names = [entry.name for entry in dir_it]
    names.sort(key=extr_num)
    clean_clusters = [load_cluster(clusters_dir + name) for name in names if ("clean" in name)]
    clean_clusters = [[msg.split() for msg in clust] for clust in clean_clusters]
    raw_clusters = [load_cluster(clusters_dir + name) for name in names if ("raw" in name)]
    two_dim_clusters = [np.load(clusters_dir + name) for name in names if ("enc" in name)]
    return clean_clusters, raw_clusters, two_dim_clusters
    
def parse_clusters(clean_clusters, raw_clusters, two_dim_clusters):
    """
    Analyzes and prints results for clusters previously loaded from disk.
    
    Args:
        clean_clusters (list): Cleaned tokenized messages.
        raw_clusters (list): Raw message strings.
        two_dim_clusters (list): 2D encoded vectors.
    """
    dataset = []
    for cluster in clean_clusters:
        dataset += cluster
    wlists = [create_sorted_wlist(cluster) for cluster in clean_clusters]
    ignored_ct = [tup[0] for tup in create_sorted_wlist(dataset)[:n_most_freq_ignored]]
    mfw = most_freq_words(n_clust_info, wlists, ignored_ct)
    hkw = search_hate_words(raw_clusters, kw_file)
    clust_n_msg = [(i, len(clust)) for i, clust in enumerate(clean_clusters)]
    print_clusters_info(clust_n_msg, mfw, hkw)
    plot_clusters(two_dim_clusters)