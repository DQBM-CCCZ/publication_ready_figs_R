# Block 4b: Compare rainbow and viridis on the same gene subset
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
variance <- apply(counts, 1, var)
top <- head(order(variance, decreasing = TRUE), 30)
z <- t(scale(t(as.matrix(counts[top, ]))))
# Continue here.
