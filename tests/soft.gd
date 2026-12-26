extends RefCounted
## Cheaper settings for the software renderer used in automated checks. The look stays the same, only sampling is coarser.
static func apply(v: Viewport) -> void:
	v.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED; RenderingServer.directional_shadow_atlas_set_size(2048, true); RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW); RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW); v.positional_shadow_atlas_size = 1024
