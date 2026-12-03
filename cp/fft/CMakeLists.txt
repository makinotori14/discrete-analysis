cmake_minimum_required(VERSION 3.16)
project(fft LANGUAGES CXX)

add_executable(fft main.cpp)

set_target_properties(fft PROPERTIES
    CXX_STANDARD 20
    CXX_STANDARD_REQUIRED ON
    CXX_EXTENSIONS OFF
)

configure_file(input.mp3 input.mp3 COPYONLY)
