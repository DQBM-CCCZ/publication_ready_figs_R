# Source this file after loading ggplot2. Use a named pair for two conditions.
conditions <- c(none = '#0072B2', sucrose = '#C55300')
sequential <- function(n) grDevices::hcl.colors(n, 'Viridis')
diverging <- function(n) grDevices::hcl.colors(n, 'Blue-Red 3')

theme_publication <- function(size = 10, family = 'sans') {
  theme_classic(base_size = size, base_family = family) +
    theme(axis.text = element_text(size = size, colour = 'black'),
          axis.title = element_text(size = size),
          plot.title = element_text(size = size + 1, face = 'bold'),
          plot.tag = element_text(size = size + 1, face = 'bold'))
}

export_figure <- function(plot, path, width_mm, height_mm, dpi = 600) {
  stopifnot(tolower(tools::file_ext(path)) %in% c('pdf', 'tif', 'tiff', 'png'))
  if (tolower(tools::file_ext(path)) %in% c('tiff', 'tif') && capabilities('cairo')) {
    old <- options(bitmapType = 'cairo')
    on.exit(options(old))
  }
  ggsave(path, plot = plot, width = width_mm, height = height_mm,
         units = 'mm', dpi = dpi, bg = 'white')
}
