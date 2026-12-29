from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import get
from conan.tools.system.package_manager import Apt

required_conan_version = ">=2.1"

class ConanArmadillo(ConanFile):
  name = "armadillo"
  version = "15.8.1"

  package_type = "shared-library"
  settings = "os", "arch", "compiler", "build_type"

  def validate(self):
    if self.settings.os != "Linux":
      raise ConanInvalidConfiguration("Armadillo is only supported on Linux")

    if self.settings.arch != "x86_64":
      raise ConanInvalidConfiguration("Armadillo is only supported on x86_64 architecture")

  def system_requirements(self):
    apt = Apt(self)
    apt.install([
      "libopenblas-dev",
      "liblapack-dev",
    ])

  def package_id(self):
    self.info.settings.rm_safe("compiler.cppstd")

  def layout(self):
    cmake_layout(self)

  def source(self):
    get(self, url=f"https://sourceforge.net/projects/arma/files/armadillo-{self.version}.tar.xz", strip_root=True)

  def generate(self):
    tc = CMakeToolchain(self)

    tc.variables["BUILD_SHARED_LIBS"] = True
    tc.variables["ARMA_USE_BLAS"] = "ON"
    tc.variables["ARMA_USE_LAPACK"] = "ON"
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
    self.cpp_info.set_property("cmake_file_name", "Armadillo")
    self.cpp_info.set_property("cmake_target_name", "Armadillo::Armadillo")

    self.cpp_info.includedirs = ["include"]
    self.cpp_info.libdirs = ["lib"]
    self.cpp_info.libs = ["armadillo"]
