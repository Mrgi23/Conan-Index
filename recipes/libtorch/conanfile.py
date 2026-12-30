from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import download
from conan.tools.scm import Git
from conan.tools.system.package_manager import Apt

import os
import subprocess

required_conan_version = ">=2.1"

class ConanLibTorch(ConanFile):
  name = "libtorch"
  version = "2.16.0-cu135"

  package_type = "shared-library"
  settings = "os", "arch", "compiler", "build_type"

  @property
  def pytorch_version(self):
    return str(self.version).split("-")[0]

  @property
  def cuda_version(self):
    cuda = str(self.version).split("-cu")[1]
    return f"{cuda[:-1]}.{cuda[-1]}"

  def validate(self):
    if self.settings.os != "Linux":
      raise ConanInvalidConfiguration("LibTorch is only supported on Linux")

    if self.settings.arch != "x86_64":
      raise ConanInvalidConfiguration("LibTorch is only supported on x86_64")

  def package_id(self):
    self.info.settings.rm_safe("compiler.cppstd")

  def layout(self):
    cmake_layout(self)

  def system_requirements(self):
    with open("/etc/os-release") as f:
      release = next(
        line.split("=", 1)[1].strip().strip('"').replace(".", "")
        for line in f
        if line.startswith("VERSION_ID=")
      )

    keyring_url = (
      "https://developer.download.nvidia.com/compute/cuda/"
      f"repos/ubuntu{release}/x86_64/"
      "cuda-keyring_1.1-1_all.deb"
    )

    mode = self.conf.get(
      "tools.system.package_manager:mode",
      default="check"
    )

    if mode == "install" and not os.path.exists(
      "/usr/share/keyrings/cuda-archive-keyring.gpg"
    ):

      keyring_path = "/tmp/cuda-keyring_1.1-1_all.deb"
      download(self, keyring_url, keyring_path)

      sudo = self.conf.get(
        "tools.system.package_manager:sudo",
        default=False
      )
      command = ["sudo"] if sudo else []

      subprocess.run(command + ["dpkg", "-i", keyring_path], check=True)

      os.remove(keyring_path)

    Apt(self).install([
      f"cuda-toolkit-{self.cuda_version.replace(".", "-")}",
      f"libcudnn9-cuda-{self.cuda_version.split('.')[0]}",
      f"libcudnn9-dev-cuda-{self.cuda_version.split('.')[0]}",
      "libopenblas-dev",
      "liblapack-dev",
      "python3.14"
    ], update=True)

  def source(self):
    git = Git(self)
    git.clone("https://github.com/pytorch/pytorch.git", target=".")
    git.checkout(f"v{self.pytorch_version}")
    git.run("submodule update --init --recursive")

  def generate(self):
    tc = CMakeToolchain(self)

    tc.variables["BUILD_SHARED_LIBS"] = True

    tc.variables["USE_CUDA"] = True
    tc.variables["USE_CUDNN"] = True
    tc.variables["BUILD_PYTHON"] = True
    tc.variables["USE_NCCL"] = False
    tc.variables["USE_DISTRIBUTED"] = False
    tc.variables["USE_VULKAN"] = False
    tc.variables["USE_XPU"] = False
    tc.variables["USE_FLASH_ATTENTION"] = False
    tc.variables["BUILD_TEST"] = False

    tc.variables["TORCH_CUDA_ARCH_LIST"] = "8.6;8.9;9.0;12.0"

    tc.variables["CMAKE_C_COMPILER"] = "/usr/bin/gcc-14"
    tc.variables["CMAKE_CXX_COMPILER"] = "/usr/bin/g++-14"
    tc.variables["CMAKE_CUDA_HOST_COMPILER"] = "/usr/bin/g++-14"
    tc.variables["CMAKE_CUDA_COMPILER"] = (f"/usr/local/cuda-{self.cuda_version}/bin/nvcc")
    tc.variables["CUDA_TOOLKIT_ROOT_DIR"] = (f"/usr/local/cuda-{self.cuda_version}")
    tc.variables["Python_EXECUTABLE"] = "/usr/bin/python3.14"
    tc.variables["Python3_EXECUTABLE"] = "/usr/bin/python3.14"

    tc.generate()

  def build(self):
    cmake = CMake(self)
    cmake.configure()
    cmake.build()

  def package(self):
    cmake = CMake(self)
    cmake.install()

  def package_info(self):
    self.cpp_info.set_property("cmake_find_mode", "none")
    self.cpp_info.set_property("cmake_file_name", "Torch")

    self.cpp_info.includedirs = ["include"]
    self.cpp_info.libdirs = ["lib"]
    self.cpp_info.builddirs = ["share/cmake"]
