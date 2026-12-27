// Independent exhaustive UK M1 score reference; no gretl library required.
// Input: 86 rows of response, 20 candidate columns, including constant.
// Each branch uses a Schur-complement update of the Gram matrix to get RSS.
// Long double arithmetic is used for this highly collinear lag design.
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

constexpr int K = 20;
constexpr int D = K + 1;
constexpr int T = 86;
constexpr int MASKS = 1 << K;
using Real = long double;

struct Enumeration {
    Real data[T][D]{};
    std::vector<Real> score = std::vector<Real>(MASKS, std::numeric_limits<Real>::infinity());
    int n = 0, first = 0;
    bool mixed_sample = false;
    int count = 0;

    static int model_size(int mask) {
        int k = 0;
        for (; mask; mask &= mask - 1) ++k;
        return k;
    }

    void visit(const Real* G, int dim, int offset, int mask, int k) {
        if (mask) {
            int maxlag = 0;
            for (int l = 1; l <= 4; ++l)
                if (mask & (1 << (l - 1))) maxlag = l;
            if (!mixed_sample || maxlag == first) {
                if (!(G[0] > 0) || !std::isfinite(G[0]))
                    throw std::runtime_error("invalid residual sum of squares");
                const int penalty_n = mixed_sample ? T : n;
                const Real two_pi = 2 * std::acos(-1.0L);
                score[mask] = n * (std::log(two_pi * G[0] / n) + 1)
                              + k * std::log(penalty_n / two_pi);
                ++count;
            }
        }
        for (int a = 1; a < dim; ++a) {
            // Column zero is the response. Condition on column a and
            // discard earlier candidates so each mask is visited once.
            int d = dim - a;
            Real H[D*D];
            Real pivot = G[a*dim+a];
            if (!(pivot > 0)) throw std::runtime_error("nonpositive pivot");
            Real inv = 1 / pivot;
            Real q = G[a] * inv;
            H[0] = G[0] - G[a] * q;
            for (int i = 1; i < d; ++i) {
                int ii = a + i;
                H[i] = G[ii] - G[a*dim+ii] * q;
                H[i*d] = H[i];
                for (int j = 1; j < d; ++j) {
                    int jj = a + j;
                    H[i*d+j] = G[ii*dim+jj] - G[ii*dim+a] * inv * G[a*dim+jj];
                }
            }
            visit(H, d, offset + a, mask | (1 << (offset + a - 1)), k + 1);
        }
    }

    void compute(int start, bool mixed) {
        first = start;
        mixed_sample = mixed;
        n = T - start;
        Real G[D*D]{};
        for (int i = 0; i < D; ++i)
            for (int j = 0; j < D; ++j)
                for (int t = start; t < T; ++t)
                    G[i*D+j] += data[t][i] * data[t][j];
        visit(G, D, 0, 0, 0);
    }

    void report(const char* label) const {
        if (count != MASKS - 1) throw std::runtime_error("incomplete enumeration");
        const int best = int(std::min_element(score.begin()+1, score.end()) - score.begin());
        Real z = 0, mean = 0, pip[K]{};
        for (int m = 1; m < MASKS; ++m) {
            // The admissible binomial prior with p=.5 is uniform.
            Real w = std::exp(-0.5L * (score[m] - score[best]));
            z += w;
            mean += w * model_size(m);
            for (int j = 0; j < K; ++j)
                if (m & (1 << j)) pip[j] += w;
        }
        std::cout << std::setprecision(15) << label << " " << count << " " << best
                  << " " << score[best] << " " << 1/z << " " << mean/z;
        for (int j = 0; j < K; ++j) std::cout << " " << pip[j]/z;
        std::cout << "\n";
    }

    void reset() {
        count = 0;
        std::fill(score.begin(), score.end(), std::numeric_limits<Real>::infinity());
    }
};

int main() {
    try {
        Enumeration e;
        for (int t = 0; t < T; ++t)
            for (int j = 0; j < D; ++j)
                if (!(std::cin >> e.data[t][j])) throw std::runtime_error("incomplete input");
        for (int first = 0; first <= 4; ++first) e.compute(first, true);
        e.report("legacy_mixed");
        e.reset();
        e.compute(4, false);
        e.report("common82");
        e.reset();
        e.compute(0, false);
        e.report("common86");
    } catch (const std::exception& ex) {
        std::cerr << ex.what() << "\n";
        return EXIT_FAILURE;
    }
}
