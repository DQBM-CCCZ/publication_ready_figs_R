# Block 3: Stack the 3 h and 24 h contrasts and facet by time
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
summary(data$diff)
# Continue here.
