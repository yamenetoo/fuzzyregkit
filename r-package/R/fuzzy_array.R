#' Triangular fuzzy numbers from centre and spreads
#'
#' @param m centre (peak); @param l left spread; @param r right spread (default \code{l}).
#' @return object of class \code{fuzzy_array}: list with \code{m}, \code{l}, \code{r}.
#' @export
fuzzy_triangular <- function(m, l, r = l) {
  stopifnot(length(m) == length(l), length(m) == length(r), all(l >= 0), all(r >= 0))
  structure(list(m = as.numeric(m), l = as.numeric(l), r = as.numeric(r)), class = "fuzzy_array")
}
#' @export
print.fuzzy_array <- function(x, ...) {
  cat("fuzzy_array of", length(x$m), "triangular numbers (m - l, m, m + r)\n")
  k <- seq_len(min(3, length(x$m)))
  print(data.frame(lower = x$m[k] - x$l[k], m = x$m[k], upper = x$m[k] + x$r[k]))
  invisible(x)
}
