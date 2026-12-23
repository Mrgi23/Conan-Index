from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.scm import Git
from conan.tools.system.package_manager import Apt

required_conan_version = ">=2.1"

class ConanOpenCVArmv8(ConanFile):
  name = "opencv-armv8"
  version = "4.14.0"

  package_type = "shared-library"
  settings = "os", "arch", "compiler", "build_type"

  options = {
    "shared": [True]
  }
  default_options = {
    "shared": True
  }

  def validate(self):
    if self.settings.os != "Linux":
      raise ConanInvalidConfiguration("OpenCV ARMv8 is only supported on Linux")

    if self.settings.arch != "armv8":
      raise ConanInvalidConfiguration("OpenCV ARMv8 is only supported on armv8 architecture")

  def package_id(self):
    self.info.settings.rm_safe("compiler.cppstd")

  def layout(self):
    cmake_layout(self)

  def build_system_requirements(self):
    Apt(self).install([
      "build-essential",
      "cmake",
      "ninja-build",
      "git",
      "pkg-config",
    ])

  def system_requirements(self):
    Apt(self).install([
      "libeigen3-dev",
      "libjpeg-dev",
      "libpng-dev",
      "libtiff-dev",
      "libwebp-dev",
      "libopenexr-dev",
      "libopenjp2-7-dev",
      "libavif-dev",
      "libavcodec-dev",
      "libavformat-dev",
      "libavutil-dev",
      "libswscale-dev",
      "libgstreamer1.0-dev",
      "libgstreamer-plugins-base1.0-dev",
      "libv4l-dev",
      "libgtk-3-dev",
      "libopenblas-dev",
      "liblapacke-dev",
    ])

  def source(self):
    git = Git(self)
    git.clone("https://github.com/opencv/opencv.git", target=".")
    git.checkout(self.version)

  def generate(self):
    tc = CMakeToolchain(self)

    # Shared library setting
    tc.variables["BUILD_SHARED_LIBS"] = bool(self.options.shared)
    tc.variables["BUILD_opencv_world"] = True

    # Optimization settings
    tc.variables["CPU_BASELINE"] = "NEON"
    tc.variables["CPU_DISPATCH"] = ""

    # Image format support
    tc.variables["WITH_PNG"] = True
    tc.variables["BUILD_PNG"] = True
    tc.variables["WITH_JPEG"] = True
    tc.variables["WITH_WEBP"] = True
    tc.variables["WITH_TIFF"] = True
    tc.variables["WITH_OPENJPEG"] = True
    tc.variables["WITH_OPENEXR"] = True
    tc.variables["WITH_AVIF"] = True

    # Video
    tc.variables["WITH_FFMPEG"] = True
    tc.variables["WITH_GSTREAMER"] = True
    tc.variables["WITH_V4L"] = True

    # Performance settings
    tc.variables["WITH_EIGEN"] = True
    tc.variables["WITH_OPENMP"] = True
    tc.variables["WITH_TBB"] = False
    tc.variables["WITH_IPP"] = False
    tc.variables["WITH_OPENCL"] = False

    # GUI
    tc.variables["WITH_GTK"] = True
    tc.variables["WITH_QT"] = False
    tc.variables["WITH_OPENGL"] = False

    # Disable unnecessary build targets
    tc.variables["BUILD_TESTS"] = False
    tc.variables["BUILD_PERF_TESTS"] = False
    tc.variables["BUILD_EXAMPLES"] = False
    tc.variables["BUILD_DOCS"] = False
    tc.variables["BUILD_opencv_python3"] = False
    tc.variables["BUILD_opencv_python2"] = False
    tc.variables["BUILD_JAVA"] = False
    tc.variables["BUILD_opencv_apps"] = False

    tc.generate()

  def build(self):
    cmake = CMake(self)
    cmake.configure()
    cmake.build()

  def package(self):
    cmake = CMake(self)
    cmake.install()

  def package_info(self):
    self.cpp_info.set_property("cmake_file_name", "OpenCV-armv8")
    self.cpp_info.set_property("cmake_target_name", "OpenCV-armv8::OpenCV-armv8")

    self.cpp_info.includedirs = ["include/opencv4"]
    self.cpp_info.libdirs = ["lib"]
    self.cpp_info.libs = ["opencv_world"]
