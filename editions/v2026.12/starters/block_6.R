# Block 6: Add a third panel and a shared figure title
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
library(patchwork)
p1 <- ggplot(data$diff, aes(sucrose_3h_lfc)) + geom_histogram(bins = 30)
p2 <- ggplot(data$diff, aes(sucrose_24h_lfc)) + geom_histogram(bins = 30)
p1 | p2
# Continue here.
