#' Squared Diamond distance and quality metrics
#'
#' Diamond (1988): (m-m')^2 + ((m-l)-(m'-l'))^2 + ((m+r)-(m'+r'))^2.
#' @param x,y \code{fuzzy_array} objects of equal length
#' @export
diamond_sq <- function(x, y) {
  (x$m - y$m)^2 + ((x$m - x$l) - (y$m - y$l))^2 + ((x$m + x$r) - (y$m + y$r))^2
}
#' @rdname diamond_sq
#' @export
rmse <- function(x, y) sqrt(mean(diamond_sq(x, y)))
#' @rdname diamond_sq
#' @export
fuzzy_r2 <- function(x, y) {
  mean_fz <- fuzzy_triangular(rep(mean(x$m), length(x$m)), rep(mean(x$l), length(x$m)), rep(mean(x$r), length(x$m)))
  1 - sum(diamond_sq(x, y)) / sum(diamond_sq(x, mean_fz))
}
#' @rdname diamond_sq
#' @export
evaluate <- function(x, y) {
  lo_x <- x$m - x$l; up_x <- x$m + x$r; lo_y <- y$m - y$l; up_y <- y$m + y$r
  inter <- pmax(0, pmin(up_x, up_y) - pmax(lo_x, lo_y)); union <- pmax(up_x, up_y) - pmin(lo_x, lo_y)
  c(rmse = rmse(x, y), r2 = fuzzy_r2(x, y), coverage = mean(lo_y <= lo_x + 1e-12 & up_y >= up_x - 1e-12),
    overlap = mean(ifelse(union > 0, inter / union, 1)), mean_width = mean(up_y - lo_y))
}
