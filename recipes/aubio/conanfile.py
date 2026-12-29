from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.env import Environment
from conan.tools.files import chdir, download
from conan.tools.gnu import PkgConfigDeps
from conan.tools.scm import Git

import os
import shutil

required_conan_version = ">=2.1"

class ConanAubio(ConanFile):
  name = "aubio"
  version = "0.4.9"

  package_type = "shared-library"
  settings = "os", "arch", "compiler", "build_type"

  def validate(self):
    if self.settings.os != "Linux":
        raise ConanInvalidConfiguration("Aubio is only supported on Linux")

    if self.settings.arch != "x86_64":
        raise ConanInvalidConfiguration("Aubio is only supported on x86_64 architecture")

  def layout(self):
    self.folders.source = "src"
    self.folders.build = "build"

  def requirements(self):
    self.requires("fftw/3.3.10")
    self.requires("libsamplerate/0.2.2")
    self.requires("libsndfile/1.2.2")

  def source(self):
    git = Git(self)
    git.clone("https://github.com/aubio/aubio.git", target=".")
    git.checkout(self.version)

    waf_url = "https://waf.io/waf-2.0.25"
    waf_path = os.path.join(self.source_folder, "waf")

    download(self, waf_url, waf_path)
    os.chmod(waf_path, 0o755)

  def generate(self):
    PkgConfigDeps(self).generate()

    env = Environment()
    env.prepend_path("PKG_CONFIG_PATH", self.generators_folder)
    env.vars(self).save_script("aubio_build_env")

  def build(self):
    with chdir(self, self.source_folder):
      jobs = self.conf.get("tools.build:jobs", default=4)
      build_type = str(self.settings.build_type).lower()

      self.run(
        "python3 waf configure "
        "--prefix=/usr "
        "--libdir=/usr/lib "
        f"--build-type={build_type} "
        "--enable-fftw3f "
        "--enable-samplerate "
        "--enable-sndfile "
        "--disable-avcodec "
        "--disable-jack",
        env="aubio_build_env"
      )

      self.run(f"python3 waf build --jobs={jobs}", env="aubio_build_env")

  def package(self):
    with chdir(self, self.source_folder):
      self.run(
        f'python3 waf install --destdir="{self.package_folder}"',
        env="aubio_build_env"
      )

    usr_dir = os.path.join(self.package_folder, "usr")
    for folder in ("include", "lib"):
      src = os.path.join(usr_dir, folder)
      dst = os.path.join(self.package_folder, folder)

      if os.path.isdir(src):
        shutil.move(src, dst)

    static_lib = os.path.join(self.package_folder, "lib", "libaubio.a")
    if os.path.isfile(static_lib):
      os.remove(static_lib)

    shutil.rmtree(usr_dir, ignore_errors=True)

  def package_info(self):
    self.cpp_info.set_property("cmake_file_name", "Aubio")
    self.cpp_info.set_property("cmake_target_name", "Aubio::Aubio")

    self.cpp_info.includedirs = ["include"]
    self.cpp_info.libdirs = ["lib"]
    self.cpp_info.libs = ["aubio"]
