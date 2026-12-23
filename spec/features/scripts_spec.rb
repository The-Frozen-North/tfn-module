# require 'pry'

RSpec.describe "Scripts" do
  describe "nwnsc" do
	  it "compiles successfully" do
		scripts_compiled = system("mkdir -p spec_output && cd src/nss && ../../tools/linux/nwnsc/nwnsc -oe -i . -i ../../nwn-base-scripts -b ../../spec_output *.nss")
		
		expect(scripts_compiled).to be true
	  end
  end
end