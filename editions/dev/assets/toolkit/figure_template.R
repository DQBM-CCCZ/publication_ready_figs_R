# Run from the course root, or the root of the extracted workshop ZIP.
# Re-running replaces the four files in figures/ with these names.
library(ggplot2)
library(patchwork)
source('assets/toolkit/publication.R')
d <- readRDS('assets/data/data.rds')$diff
stopifnot(!anyDuplicated(d$Gene_ID))

# Block 1: which axis is which? Why is equal change difficult to judge?
draft <- ggplot(d, aes(sucrose_3h_lfc, sucrose_24h_lfc)) +
  geom_point(size = 3) + labs(title = 'Results', x = 'x', y = 'y')

# Blocks 2-4: inspect range(d$sucrose_24h_lfc), then label both contrasts.
limit <- max(abs(c(d$sucrose_3h_lfc, d$sucrose_24h_lfc)))
comparison <- ggplot(d, aes(sucrose_3h_lfc, sucrose_24h_lfc)) +
  geom_abline(slope = 1, intercept = 0, linetype = 2) +
  geom_count(alpha = 0.6) + scale_size_area(max_size = 5, name = "Genes") +
  theme_publication() + theme(legend.position = "bottom") +
  coord_equal(xlim = c(-limit, limit), ylim = c(-limit, limit)) +
  labs(title = 'Sucrose vs control', x = '3 h log2 fold change',
       y = '24 h log2 fold change')

# Block 5: actual size first, then choose the raster resolution.
dir.create('figures', showWarnings = FALSE)
export_figure(draft, 'figures/draft.png', 85, 85, 150)
export_figure(comparison, 'figures/comparison.tiff', 85, 85)

# Blocks 6-7: add the marginal distribution, not a second inferential test.
distribution <- ggplot(d, aes(sucrose_24h_lfc)) +
  geom_histogram(binwidth = 0.2, center = 0, fill = 'grey35', colour = 'white') +
  labs(title = 'Distribution at 24 h', x = '24 h log2 fold change', y = 'Genes') +
  theme_publication()
figure <- (comparison | distribution) + plot_annotation(tag_levels = 'A')
export_figure(figure, 'figures/panels.pdf', 180, 95)
export_figure(figure, 'figures/panels.png', 180, 95, 150)
