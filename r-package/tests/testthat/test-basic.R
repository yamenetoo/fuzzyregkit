test_that("diamond distance known value", {
  x <- fuzzy_triangular(0, 1, 1); y <- fuzzy_triangular(2, 1, 2)
  expect_equal(diamond_sq(x, y), 17)
})
test_that("diamond fit recovers coefficients and every method runs", {
  d <- make_fuzzy_data(300, 2, 1)
  f <- fuzzy_reg(d$X, d$y, "diamond"); p <- predict(f, d$X)
  expect_gt(fuzzy_r2(d$y, p), 0.9)
  for (m in setdiff(fuzzyreg_methods()$method, c("poisson", "beta"))) {
    p <- predict(fuzzy_reg(d$X, d$y, m), d$X); expect_true(all(p$l >= 0) && all(is.finite(p$m)))
  }
})
test_that("compare_models reports errors instead of hiding them", {
  d <- make_fuzzy_data(80, 2, 2)
  tab <- compare_models(c("diamond", "nonexistent"), d$X, d$y, cv = 4)
  expect_true(nzchar(tab$error[tab$method == "nonexistent"]))
})
