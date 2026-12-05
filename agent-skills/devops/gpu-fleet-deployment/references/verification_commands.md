# lspci output for AMD Radeon 780M detection
03:00.0 VGA compatible controller: Advanced Micro Devices, Inc. [AMD/ATI] Radeon RX 6600/6700/6800M Series (rev c7) (prog-if 00 [VGA controller])
	Subsystem: ASUSTeK Computer Inc. Device 8774
	Flags: bus master, fast devsel, latency 0, IRQ 16
	Memory at <ignored> (64-bit, prefetchable)
	I/O ports at e000 [size=256]
	Memory at fea00000 (32-bit, non-prefetchable) [size=256K]
	Expansion ROM at <ignored> [disabled] [size=128K]
	Capabilities: <access denied>
	Kernel driver in use: amdgpu
	Kernel modules: amdgpu

# rocminfo output for HIP/ROCm verification
===============================
System wide information
===============================
  Agent:	0
    Name:				amdgpu
    Uuid:					GPU-2f891ad3-d6e3-11e9-a8f7-0242ac120002
    Vendor Name:		Advanced Micro Devices, Inc. [1002]
    Vendor Id:			1002
    Device Name:		gfx1031
    Device Id:			73df []
    ... [truncated]
===============================
Memory Info
===============================
  Memory Type			: GDDR6
  Heap[0] Size			: 8388608 KiB (8192 MiB)
  Heap[1] Size			: 16777216 KiB (16384 MiB)
  ...
===============================
Cache Info
===============================
  L1: 128KB
  L2: 4MB
  ...

# Example of verifying GTT configuration after grub update
watch -n 1 "cat /sys/kernel/debug/dri/0/amdgpu_vram_vis_total"
# Should show the target value in bytes (e.g., 10289074176 for 9.58GB)