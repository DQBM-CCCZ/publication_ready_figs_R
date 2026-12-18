# Block 4a: Add a fitted line and report the correlation
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
ggplot(data$diff, aes(sucrose_3h_lfc, sucrose_24h_lfc)) + geom_point()
# Continue here.
