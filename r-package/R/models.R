# Each learner takes (X matrix, y numeric) and returns a predict function(Xnew).
.learners <- list(
  diamond = function(X, y, ...) { d <- data.frame(X, y = y); f <- stats::lm(y ~ ., d)
    function(Xn) stats::predict(f, data.frame(Xn)) },
  ridge = function(X, y, lambda = 1, ...) { f <- glmnet::glmnet(X, y, alpha = 0, lambda = lambda)
    function(Xn) as.numeric(stats::predict(f, as.matrix(Xn))) },
  lasso = function(X, y, lambda = 0.05, ...) { f <- glmnet::glmnet(X, y, alpha = 1, lambda = lambda)
    function(Xn) as.numeric(stats::predict(f, as.matrix(Xn))) },
  robust_m = function(X, y, ...) { d <- data.frame(X, y = y); f <- MASS::rlm(y ~ ., d, maxit = 100)
    function(Xn) stats::predict(f, data.frame(Xn)) },
  quantile = function(X, y, tau = 0.5, ...) { d <- data.frame(X, y = y); f <- quantreg::rq(y ~ ., tau = tau, data = d)
    function(Xn) stats::predict(f, data.frame(Xn)) },
  additive = function(X, y, ...) { d <- data.frame(X, y = y)
    f <- mgcv::gam(stats::as.formula(paste("y ~", paste0("s(", colnames(X), ")", collapse = " + "))), data = d)
    function(Xn) as.numeric(stats::predict(f, data.frame(Xn))) },
  pls = function(X, y, ncomp = 2, ...) { d <- data.frame(y = y); d$X <- I(as.matrix(X))
    f <- pls::plsr(y ~ X, ncomp = ncomp, data = d)
    function(Xn) as.numeric(stats::predict(f, newdata = data.frame(X = I(as.matrix(Xn))), ncomp = ncomp)) },
  poisson = function(X, y, ...) { d <- data.frame(X, y = pmax(y, 0)); f <- stats::glm(y ~ ., d, family = poisson())
    function(Xn) stats::predict(f, data.frame(Xn), type = "response") },
  beta = function(X, y, ...) { d <- data.frame(X, y = pmin(pmax(y, 1e-4), 1 - 1e-4)); f <- betareg::betareg(y ~ ., d)
    function(Xn) as.numeric(stats::predict(f, data.frame(Xn))) }
)
.refs <- list(
  diamond = "Diamond (1988) Information Sciences 46:141-157; Celmins (1987) Fuzzy Sets and Systems 22:245-269",
  ridge = "Hoerl & Kennard (1970) Technometrics 12:55-67; fuzzy ridge: Akbari & Hesamian, arXiv:1903.00351",
  lasso = "Tibshirani (1996) JRSS B 58:267-288; fuzzy adaptive lasso, Int J Fuzzy Syst, doi:10.1007/s40815-021-01156-0",
  robust_m = "Huber (1964); M-estimation for fuzzy random variables, JCAM, doi:10.1016/j.cam.2020.113270",
  quantile = "Koenker & Bassett (1978) Econometrica 46:33-50; Hesamian & Akbari (2018) fuzzy quantile regression",
  additive = "Hesamian & Akbari (2020) Applied Soft Computing 95:106507, doi:10.1016/j.asoc.2020.106507",
  pls = "Wold et al. (1984) SIAM J Sci Stat Comput 5:735-743",
  poisson = "Fuzzy log-Poisson regression, Int J Fuzzy Syst (2018), doi:10.1007/s40815-018-0564-6",
  beta = "Calcagni & Lombardi (2022) AStA, doi:10.1007/s10182-021-00407-7; Ferrari & Cribari-Neto (2004)"
)
#' Methods available and their references
#' @export
fuzzyreg_methods <- function() data.frame(method = names(.learners), reference = unlist(.refs[names(.learners)]), row.names = NULL)
#' References of one method
#' @param method method name
#' @export
fuzzyreg_reference <- function(method) .refs[[method]]

#' Fit a fuzzy regression (componentwise)
#'
#' Applies the estimator \code{method} to the centre and to the left and right spreads of the
#' fuzzy response \code{y}. Exact for linear smoothers under Diamond's distance; otherwise the
#' componentwise form of the cited estimator. Predicted spreads are clipped at zero.
#' @param X numeric matrix or data frame of crisp predictors
#' @param y \code{fuzzy_array}
#' @param method one of \code{fuzzyreg_methods()$method}
#' @param ... passed to the learner (e.g. \code{lambda}, \code{tau}, \code{ncomp})
#' @export
fuzzy_reg <- function(X, y, method = "diamond", ...) {
  if (!method %in% names(.learners)) stop("unknown method; see fuzzyreg_methods()")
  X <- as.data.frame(X)
  if (is.null(colnames(X)) || any(colnames(X) == "")) colnames(X) <- paste0("x", seq_len(ncol(X)))
  Xm <- as.matrix(X)
  L <- .learners[[method]]
  if (method == "beta") { # beta needs a (0,1) response: lower end, centre, upper end
    f <- lapply(list(y$m - y$l, y$m, y$m + y$r), function(t) L(X, t, ...))
    structure(list(f = f, method = method, beta = TRUE, X = colnames(X)), class = "fuzzyreg_fit")
  } else {
    f <- list(m = L(if (method %in% c("ridge", "lasso")) Xm else X, y$m, ...),
              l = L(if (method %in% c("ridge", "lasso")) Xm else X, y$l, ...),
              r = L(if (method %in% c("ridge", "lasso")) Xm else X, y$r, ...))
    structure(list(f = f, method = method, beta = FALSE, X = colnames(X)), class = "fuzzyreg_fit")
  }
}
#' @export
predict.fuzzyreg_fit <- function(object, newdata, ...) {
  Xn <- as.data.frame(newdata); colnames(Xn) <- object$X
  if (isTRUE(object$beta)) {
    P <- t(apply(cbind(object$f[[1]](Xn), object$f[[2]](Xn), object$f[[3]](Xn)), 1, sort))
    return(fuzzy_triangular(P[, 2], P[, 2] - P[, 1], P[, 3] - P[, 2]))
  }
  M <- if (object$method %in% c("ridge", "lasso")) as.matrix(Xn) else Xn
  fuzzy_triangular(object$f$m(M), pmax(object$f$l(M), 0), pmax(object$f$r(M), 0))
}
#' @export
print.fuzzyreg_fit <- function(x, ...) { cat("fuzzy regression, method:", x$method, "\nReference:", fuzzyreg_reference(x$method), "\n"); invisible(x) }

#' Simulated triangular fuzzy data
#' @param n sample size; @param p predictors; @param seed random seed
#' @export
make_fuzzy_data <- function(n = 100, p = 2, seed = 0) {
  set.seed(seed)
  X <- matrix(stats::runif(n * p, -2, 2), n, p); colnames(X) <- paste0("x", seq_len(p))
  beta <- seq(1.5, 0.5, length.out = p)
  m <- as.numeric(X %*% beta) + stats::rnorm(n, 0, 0.3)
  s <- 0.3 + 0.3 * abs(X[, 1]) + abs(stats::rnorm(n, 0, 0.05))
  list(X = X, y = fuzzy_triangular(m, s, s), beta = beta)
}

#' K-fold comparison of methods on identical folds
#' @param methods character vector of method names
#' @param X predictor matrix; @param y \code{fuzzy_array}; @param cv folds; @param seed seed
#' @export
compare_models <- function(methods, X, y, cv = 5, seed = 0) {
  set.seed(seed); n <- length(y$m); fold <- sample(rep_len(seq_len(cv), n))
  sub <- function(i) fuzzy_triangular(y$m[i], y$l[i], y$r[i])
  res <- lapply(methods, function(mt) {
    r <- tryCatch({
      sc <- sapply(seq_len(cv), function(k) { tr <- fold != k
        p <- predict(fuzzy_reg(X[tr, , drop = FALSE], sub(tr), mt), X[!tr, , drop = FALSE]); evaluate(sub(!tr), p) })
      c(as.list(rowMeans(sc)), error = "")
    }, error = function(e) list(rmse = NA, r2 = NA, coverage = NA, overlap = NA, mean_width = NA, error = conditionMessage(e)))
    data.frame(method = mt, r)
  })
  out <- do.call(rbind, res); out[order(out$rmse), ]
}
