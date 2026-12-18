# Block 1: Rotate sample labels and compare outlier display
# Run from the course project root.
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
boxplot(counts)
# Continue here.
