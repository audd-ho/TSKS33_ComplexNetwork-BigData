from load_data import *

def train_baseline(training_data):
    """
    Uses the provided dataset to train the baseline predictor. 
    Should return three things:
    r_bar: the average rating over all users and movies
    bu: vector where the i:th entry represents the bias of the i:th user compared to r_bar
    bm: vector where the i:th entry represents the bias of the i:th movie compared to r_bar
    """
    
    A = getA(training_data)
    user_ratings = training_data[:,2]
    r_bar = np.mean(user_ratings)
    c = user_ratings-r_bar ## move average so consider purely user and movie bias, more centered approach (around mean)
    b_prime = scipy.sparse.linalg.lsqr(A, c)[0]

    bu = b_prime[:2000]
    bm = b_prime[-1500:]

    return r_bar,bu,bm

def baseline_prediction(training_data,datasets_to_predict):
    """
    Uses the training_data to train the baseline predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """
    r_bar,bu,bm = train_baseline(training_data)
    #print(bu.shape)
    #print(bm.shape)
    #print(len(datasets_to_predict[0]))
    #print(len(datasets_to_predict[1]))

    # Create a list with one element for each dataset in datasets_to_predict.
    # Each entry (r_hat) should be an array with the predicted ratings for all pairs of users and movies in that dataset
    r_hats = []
    for data in datasets_to_predict:
        r_hat = []
        for u,m,_ in data:
            r_hat.append(r_bar + bu[u] + bm[m])
        r_hat = np.array(r_hat)
        r_hat[r_hat < 1] = 1
        r_hat[r_hat > 5] = 5
        r_hats.append(r_hat)

    return r_hats

def get_U_M(data):
    #print(data.shape)
    U_M = np.zeros((2000, 1500))
    for u,m,rating_data in data:
        U_M[int(u)][int(m)] = rating_data
    return U_M

def getD(U_M_original, U_M_r_tilde, u_min=1):
    #D = np.zeros((1500, 1500))
    D = np.identity(1500)
    for i in range(1500): ## if testing for 5x5 then set as 5, just to check the top left 5 by 5 D matrix
        for j in range(i):
            #print((i,j))
            ri_original = U_M_original[:, i]
            rj_original = U_M_original[:, j]
            ri_tilde = U_M_r_tilde[:, i]
            rj_tilde = U_M_r_tilde[:, j]
            #print("ri", ri.shape)
            #print("rj", rj.shape)
            common_user_presence = (ri_original != 0) & (rj_original != 0)
            u_count = np.sum(common_user_presence)
            #print(((i,j), u_count))
            if u_count >= u_min:
                #rirj = np.transpose(ri)@rj ## or np.dot(ri[common_user_presence], rj[common_user_presence]) ## filter just for efficiency
                rirj = np.dot(ri_tilde[common_user_presence], rj_tilde[common_user_presence])
                ri2 = np.sum(ri_tilde[common_user_presence]**2)
                rj2 = np.sum(rj_tilde[common_user_presence]**2)
                dij = rirj/np.sqrt(ri2*rj2)
                D[i][j] = D[j][i] = dij
                #if dij <= -1 or dij >= 1:
                #    print(((i,j), dij))
    return D
    
def neighborhood_prediction(training_data,datasets_to_predict,u_min=1,L=nr_movies):
    """
    Uses the training_data to train the improved predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """

    # ========================== Create the cosine similarity matrix D ==========================

    ## R will be UxM, Users X Movies
    # R_residual_error = R_observed-R_hat_predicted
    training_r_hat = baseline_prediction(training_data, [training_data])[0]
    
    #print(np.sum(r_hat < 1) + np.sum(r_hat > 5))
    #print(training_data[:, :2].shape)
    #print((training_data[:, 2] - r_hat).shape)

    U_M_data = get_U_M(training_data)
    U_M_predicted = get_U_M(np.append(training_data[:, :2], training_r_hat.reshape(-1, 1), axis=1))
    
    #data_with_r_residual = np.append(training_data[:, :2], (training_data[:, 2] - training_r_hat).reshape(-1, 1), axis=1)
    #U_M = get_U_M(data_with_r_residual)
    U_M_r_tilde = U_M_data-U_M_predicted
    #print("error check 1 (if r_hat got any predicted thats not between 1 to 5, inclusive):",np.sum(r_hat < 1))
    #U_M = get_U_M(np.append(training_data[:, :2], r_hat.reshape(-1, 1), axis=1))

    '''
    for i in U_M:
        num_wrong = np.sum(((i > 0) & (i < 1)) | (i < 0) | (i > 5))
        #print(num_wrong)
        if num_wrong != 0:
            print(i)
    '''
    np.save("my_r_tilde.npy", U_M_r_tilde)
    D = getD(U_M_data, U_M_r_tilde, u_min)
    #D = np.load("my_D.npy")
    #D = np.load("their_D.npy")
    #D = np.load("verification_D_mat.npy")
    np.save("my_D.npy", D)

    #print(D)
    #print(D[:5, :5])


    # Uncomment the following lines to check the correctness of the D matrix for u_min = 20 in the verification dataset
    # You should get an error that is less than 1e-5
    #
    if filename == "verification" and u_min == 20:
        error_in_D = np.linalg.norm(np.load('verification_D_mat.npy') - D)
        print("Error in D matrix: {0:.5f}\n".format(error_in_D))

    # =================== Evaluate the performance of the improved predictor ====================

    #r_hat_baseline = baseline_prediction(training_data, datasets_to_predict)
    
    reorganised_D = []
    for i in range(1500):
        #print(i)
        movie_rating_similarities = D[i]
        #sorting_prep_for_D = [(movie_rating_similarities[mov_sim_index], mov_sim_index) for mov_sim_index in range(1500) if mov_sim_index != i]
        #sorting_prep_for_D = []
        #for j in range(1500):
        #    if i != j:
        #        sorting_prep_for_D.append((movie_rating_similarities[j], j))
         ## apparently self neighbour is a thing, and like used and considered in the formula in the finality improved predidctor!!
        ## sorting_prep_for_D = [(movie_rating_similarities[mov_sim_index], mov_sim_index) for mov_sim_index in range(1500) if mov_sim_index != i]
        sorting_prep_for_D = [(movie_rating_similarities[mov_sim_index], mov_sim_index) for mov_sim_index in range(1500)]
        #sorting_prep_for_D.sort(key = lambda x: np.abs(x[0]), reverse=True)
        #print(sorting_prep_for_D[:10])
        #print()
        reorganised_D.append(sorted(sorting_prep_for_D, key=lambda x:abs(x[0]), reverse=True)[:L])

    #print(np.array(reorganised_D).shape)
    #print(reorganised_D)

    r_bar,bu,bm = train_baseline(training_data)

    improved_r_hats = []
    #for data, r_hat_baseline_predictions in zip(datasets_to_predict, r_hat_baseline):
    for data in datasets_to_predict:
        improved_r_hat = []
        l_da = len(data)
        #U_M_for_predicting = get_U_M(np.append(data[:, :2], r_hat_baseline_predictions.reshape(-1, 1), axis=1))
        #for idx, ((u,m,_),predicted_rating_um) in enumerate(zip(data, r_hat_baseline_predictions)):
        for u,m,_ in data:
            #print((idx, l_da))
            dividend = 0
            divisor = 0
            for mov_sim, mov_index in reorganised_D[m]:
                if mov_sim != 0:
                    dividend += mov_sim*U_M_r_tilde[u][mov_index]
                    divisor += np.abs(mov_sim)
            #print(dividend)
            #print(divisor)
            improved_um_prediction = r_bar + bu[u] + bm[m] #U_M_predicted[u][m] ## some u m does not have prediction value yet since did not predict (or even attempt to predict) due to not in initial training dataset

            #improved_um_prediction = predicted_rating_um
            if divisor != 0:
                improved_um_prediction += (dividend/divisor)
            improved_r_hat.append(improved_um_prediction)
        improved_r_hat = np.array(improved_r_hat)
        improved_r_hat[improved_r_hat < 1] = 1
        improved_r_hat[improved_r_hat > 5] = 5
        #print(improved_r_hat[:20])
        improved_r_hats.append(improved_r_hat)
    return improved_r_hats
    
    ## IDK????
    '''
    r_hats = []
    for data, baseline_preidction in zip(datasets_to_predict, r_hat_baseline):
        r_hat = np.zeros(len(data))
        last_movie = -1
        correction_denominator = 0
        for i in range(len(data)):
            user = data[i][0]
            movie = data[i][1]

            to_be_summed = []
            for m in range(nr_movies):
                if m != movie:
                    d_value = D[movie][m]
                    numerator = d_value * U_M_r_tilde[user][m]
                    denominator = abs(d_value)
                    to_be_summed.append((numerator, denominator, d_value, m))
            
            to_be_summed = sorted(to_be_summed, key=lambda x: x[1], reverse=True)
            #if movie == 0:
            #    print(np.array(to_be_summed)[:100])
            #    exit()
            correction_term = 0
            correction_numerator = 0
            if movie != last_movie: # The denominator only changes when evaluating a different movie from last iteration
                correction_denominator = 0
                for k in range(len(to_be_summed)):
                    temp_num = to_be_summed[k][0]
                    temp_den = to_be_summed[k][1]
                    if k > L or temp_den == 0:
                        break
                    correction_numerator += temp_num
                    correction_denominator += temp_den
            else:
                for k in range(len(to_be_summed)):
                    temp_num = to_be_summed[k][0]
                    if k > L== 0:
                        break
                    correction_numerator += temp_num

            if correction_denominator != 0:
                correction_term = correction_numerator / correction_denominator

            last_movie = movie
            r_hat[i] = clamp(baseline_preidction[i] + correction_term, 1, 5)
        r_hats.append(r_hat)
        print(r_hat[:20])
    return r_hats

def clamp(n, min, max): 
    if n < min: 
        return min
    elif n > max: 
        return max
    else: 
        return n 
    '''
def RMSE(r_hat,r):
    # Compute the RMSE between the true ratings r and the predicted ratings r_hat
    residual = r-r_hat
    rmse = np.sqrt((np.transpose(residual)@residual)/len(r))
    return rmse

def draw_histogram(r_hat,r,name=""):
    # Create the described histogram
    r_hat = np.rint(r_hat)
    plt.hist(np.abs(r_hat-r))
    plt.show()
    return 0



#filename = "../../../data/student_files/task---2"
filename = "verification"# "LiU-ID","task---2" or "verification"

training_data = load_data(filename+'.training')
test_data = load_data(filename+'.test')


# ====================================== TASK 1 ======================================
print("---- baseline predictor ----")

[r_hat_baseline_training,r_hat_baseline_test] = \
    baseline_prediction(training_data,[training_data,test_data])

rmse_baseline_training = RMSE(r_hat_baseline_training,training_data[:,2])
rmse_baseline_test = RMSE(r_hat_baseline_test,test_data[:,2])

print("Training RMSE: {0:.3f}".format(rmse_baseline_training))
print("Test RMSE: {0:.3f}".format(rmse_baseline_test))

draw_histogram(r_hat_baseline_test, test_data[:,2],"Baseline Test")


# ====================================== TASK 2 ======================================
u_min = 20 #30
L = 100 #120
## u_min=30 and L=120 for >1% improvement in test for task2 data
print("\n---- movie neighborhood predictor with u_min = {} and L = {} ----".format(u_min,L))

[r_hat_neighborhood_training,r_hat_neighborhood_test] = \
    neighborhood_prediction(training_data,[training_data,test_data],u_min,L)

rmse_neighborhood_training = RMSE(r_hat_neighborhood_training,training_data[:,2])
rmse_neighborhood_test = RMSE(r_hat_neighborhood_test,test_data[:,2])

print("Training RMSE: {0:.3f}".format(rmse_neighborhood_training))
print("Test RMSE: {0:.3f}".format(rmse_neighborhood_test))

print("\nTraining Improvement: {0:.3f}%".format(
    (rmse_baseline_training-rmse_neighborhood_training)/rmse_baseline_training*100))
print("Test Improvement: {0:.3f}%".format(
    (rmse_baseline_test-rmse_neighborhood_test)/rmse_baseline_test*100))

#draw_histogram(r_hat_neighborhood_test, test_data[:,2],"Improved Predictor Test")

'''
bb = neighborhood_prediction(training_data,[test_data],u_min,L)[0]
rrr = RMSE(bb,test_data[:,2])
print("Test RMSE: {0:.3f}".format(rrr))
print("Test Improvement: {0:.3f}%".format(
    (rmse_baseline_test-rrr)/rmse_baseline_test*100))
''' 

'''
For task---2 data on its training and test:
---- baseline predictor ----
Training RMSE: 0.886
Test RMSE: 0.901

---- movie neighborhood predictor with u_min = 30 and L = 120 ----
Training RMSE: 0.764
Test RMSE: 0.892

Training Improvement: 13.741%
Test Improvement: 1.004%
'''

'''
For verification data on its training and test:
---- baseline predictor ----
Training RMSE: 0.891
Test RMSE: 0.905

---- movie neighborhood predictor with u_min = 20 and L = 100 ----
Error in D matrix: 0.00000

Training RMSE: 0.792
Test RMSE: 0.898

Training Improvement: 11.077%
Test Improvement: 0.774%
'''