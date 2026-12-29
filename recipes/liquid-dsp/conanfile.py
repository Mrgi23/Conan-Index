from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.scm import Git

import os

required_conan_version = ">=2.1"

class ConanLiquidDsp(ConanFile):
  name = "liquid-dsp"
  version = "1.8.4"

  package_type = "shared-library"
  settings = "os", "arch", "compiler", "build_type"

  def validate(self):
    if self.settings.os != "Linux":
      raise ConanInvalidConfiguration("Liquid-DSP is only supported on Linux")

    if self.settings.arch != "x86_64":
      raise ConanInvalidConfiguration("Liquid-DSP is only supported on x86_64 architecture")

  def package_id(self):
    self.info.settings.rm_safe("compiler.cppstd")

  def layout(self):
    cmake_layout(self)

  def requirements(self):
    self.requires("fftw/3.3.10")

  def source(self):
    git = Git(self)
    git.clone("https://github.com/jgaeddert/liquid-dsp.git", target=".")
    git.checkout(f"v{self.version}")

  def generate(self):
    tc = CMakeToolchain(self)

    tc.variables["BUILD_SHARED_LIBS"] = True
    tc.variables["BUILD_STATIC_LIBS"] = False

    tc.variables["ENABLE_SIMD"] = True
    tc.variables["ENABLE_LOGGING"] = True
    tc.variables["ENABLE_COLOR"] = True
    tc.variables["FIND_FFTW"] = True

    tc.variables["BUILD_EXAMPLES"] = False
    tc.variables["BUILD_AUTOTESTS"] = False
    tc.variables["BUILD_BENCHMARKS"] = False
    tc.variables["BUILD_SANDBOX"] = False
    tc.variables["BUILD_DOC"] = False

    fftw = self.dependencies["fftw"]
    fftw_libdir = os.path.join(
      fftw.package_folder,
      fftw.cpp_info.libdirs[0]
    )
    tc.variables["CMAKE_SHARED_LINKER_FLAGS"] = f"-L{fftw_libdir}"

    tc.generate()
    CMakeDeps(self).generate()

  def build(self):
    cmake = CMake(self)
    cmake.configure()
    cmake.build()

  def package(self):
    cmake = CMake(self)
    cmake.install()

  def package_info(self):
    self.cpp_info.set_property("cmake_file_name", "LiquidDSP")
    self.cpp_info.set_property("cmake_target_name", "LiquidDSP::LiquidDSP")

    self.cpp_info.includedirs = ["include"]
    self.cpp_info.libdirs = ["lib"]
    self.cpp_info.libs = ["liquid"]
