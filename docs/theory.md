# Theory

## Fuzzy numbers as alpha-cuts

A fuzzy number $\tilde y$ is described by its nested closed intervals
$[\underline y_\alpha,\overline y_\alpha]$, $\alpha\in[0,1]$ (Zadeh 1965; Dubois & Prade 1978).
`FuzzyArray` stores the end points on a grid of $K$ levels, so *all* number types share one
data structure. The CLR summary is

$$ m=\tfrac12(\underline y_1+\overline y_1),\qquad l=m-\underline y_0,\qquad r=\overline y_0-m . $$

For a triangular number $(a,m,d)$ this gives $l=m-a$, $r=d-m$. Gaussian numbers are truncated at $k$
standard deviations (default 3) so that they have a compact support; LR numbers use reference functions
$L(x)=1-x^{q}$.

!!! warning "What the CLR summary discards"
    Models work with $(m,l,r)$ and return **triangular** predictions. The shape of the response
    (e.g. the Gaussian membership) is not predicted; only centre and support. Use a shape-aware model
    from the literature if the membership function itself is the object of study.

![alpha cuts](figures/alphacuts.svg)

## Distances

Diamond's distance (Diamond 1988) between $\tilde y=(m,l,r)$ and $\tilde y'=(m',l',r')$ is

$$ d_D^2=(m-m')^2+\big((m-l)-(m'-l')\big)^2+\big((m+r)-(m'+r')\big)^2 . $$

The Coppi et al. (2006) family $D_{\lambda\rho}$ replaces $l,r$ by $\lambda l,\rho r$; the Bertoluzza distance
integrates mid-point and radius differences over $\alpha$ with weight $\theta=1/3$ on the radius.

## Why componentwise fitting is used

For a model with **separate** functions $\hat m_i,\hat l_i,\hat r_i$, Diamond's criterion is

$$ \sum_i d_D^2 = \sum_i (m_i-\hat m_i)^2+\sum_i\big[u_i-\hat u_i\big]^2+\sum_i\big[v_i-\hat v_i\big]^2,\qquad u=m-l,\; v=m+r,\; \hat u=\hat m-\hat l,\; \hat v=\hat m+\hat r . $$

The map $(m,l,r)\mapsto(m,u,v)$ is a bijection, so the criterion separates into three crisp least-squares problems
(centre, lower end, upper end) with no coupling between them.

* **Exact** when the crisp estimator is a *linear smoother* with the same smoothing matrix for the three problems
  (OLS, ridge, polynomial/spline with fixed basis, kernel, local linear, k-NN, GP with fixed hyper-parameters, PCR with fixed
  components): $\hat u=\hat m-\hat l$ then holds identically, so fitting $m,l,r$ separately and fitting
  $m,u,v$ separately give the same prediction. `test_diamond_ls_equals_direct_minimiser` checks this numerically for `DiamondLS`.
* **Componentwise approximation** for estimators that are not linear in the response or tune themselves per
  component (lasso, adaptive lasso, PLS, boosting, SVR, neural networks, GP with fitted hyper-parameters) and for
  non-quadratic losses (Huber, quantile, LMS, Theil–Sen): the estimator is applied to $m$, $l$ and $r$ as in the cited
  articles' componentwise form. The result is a sensible fuzzy fit, not the unique minimiser of one joint criterion.
* **Spread positivity** is not guaranteed by an unconstrained fit: predictions are clipped at `min_spread`, or
  use `spread_transform="log"`, or the sign-restricted `DiamondLS(positive_spread_coefs=True)`.

## Tanaka's possibilistic regression

With symmetric triangular coefficients $A_j=(a_j,c_j)$, $\tilde Y(x)=\sum_j A_jx_j$ has centre $a^\top x$ and spread
$c^\top|x|$. At level $h$ the observed $h$-cut must be contained in the model $h$-cut, giving the linear constraints

$$ a^\top x_i+(1-h)\,c^\top|x_i|\ge m_i+(1-h)s_i,\qquad a^\top x_i-(1-h)\,c^\top|x_i|\le m_i-(1-h)s_i , $$

and the objective $\min\sum_i c^\top|x_i|$ (Tanaka et al. 1982). `TanakaLP` solves this LP with HiGHS. Observed
responses are symmetrised with $s=(l+r)/2$.

## Generalised linear families

For counts, proportions and bounded data the response is summarised by $(\mathrm{lo},m,\mathrm{hi})=(m-l,m,m+r)$ and
one GLM (Poisson/Gamma/binomial) or beta regression is fitted to each. Monotone links preserve order in the
population; the fitted values are sorted afterwards to guarantee a valid triangular number.

## Panel data and time series

`PanelFuzzy` applies the within transformation (entity demeaning) to each component. `TimeSeriesFuzzy` fits an
AR($p$) model to each component by OLS and iterates it for forecasts.
These are componentwise adaptations of the cited fuzzy panel and fuzzy ARIMA articles, not ports of their code.

## Evaluation metrics

* RMSE / MAE: root-mean / mean of the Diamond (or chosen) distance.
* Fuzzy $R^2=1-\sum d^2(\tilde y_i,\hat y_i)/\sum d^2(\tilde y_i,\bar{\tilde y})$ with $\bar{\tilde y}$ the Minkowski mean.
* Coverage: share of observed supports completely inside the predicted supports.
* Overlap: mean Jaccard index of observed and predicted supports.
