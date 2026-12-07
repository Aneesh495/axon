CXX ?= clang++
CXXFLAGS = -std=c++20 -O3 -Wall -Wextra -pthread -Iinclude

SRCS = src/main.cpp src/lexer.cpp src/parser.cpp src/typechecker.cpp src/interpreter.cpp src/stdlib.cpp
OBJS = $(SRCS:.cpp=.o)
DEPDIR = ../build/runtime-deps
DEPFILES = $(patsubst src/%.cpp,$(DEPDIR)/%.d,$(SRCS))
TARGET = ../bin/axon-runtime

all: $(TARGET)

$(TARGET): $(OBJS)
	@mkdir -p ../bin
	$(CXX) $(CXXFLAGS) -o $@ $(OBJS)

%.o: %.cpp
	@mkdir -p $(DEPDIR)
	$(CXX) $(CXXFLAGS) -MMD -MP -MF $(DEPDIR)/$(notdir $*).d -c $< -o $@

clean:
	rm -f $(OBJS) $(DEPFILES) $(TARGET)

-include $(DEPFILES)

.PHONY: all clean
